#/openrouter_checker.py
#All imports

from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Tuple
import os
import requests
from dotenv import load_dotenv
import logging
import logging.config
from typing import Optional, Dict, Any
import json
import time
from pathlib import Path
#Base config logging
CORE_DIR = Path(__file__).parent.absolute()
LOG_CONFIG = CORE_DIR / "logging.conf"
if LOG_CONFIG.exists():
    logging.config.fileConfig(str(LOG_CONFIG))
else:
    # Базовый конфиг если файла нет
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    print(f"logging.conf not found, using default configuration")
logger = logging.getLogger("my_app")
#Import api-key from env
load_dotenv()
API_KEY  = os.getenv("OPENROUTER_KEY")
#Base config OpenRouterClient
class OpenRouterClient:
    #OpenRouterClient __init__ setting
    def __init__(self, api_key: str):
        #Check api-key
        if not api_key:
            raise ValueError("API_KEY is required")
        self._api_key = api_key
        self.base_url = "https://openrouter.ai/api/v1"
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        })
    #Base get_key_info setting
    def get_key_info(self, endpoint: str, **kwargs):
        url = f"{self.base_url}/{endpoint}"
        try:
            response = self.session.get(url, timeout=30, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"OpenRouter API error: {e}")
            if hasattr(response, 'text'):
                logger.error(f"Server response: {response.text[:200]}")
            return None
    #For models post
    def post_key_info(self, endpoint: str, json_data: dict, **kwargs):
        url = f"{self.base_url}/{endpoint}"
        try:
            response = self.session.post(url, json=json_data, timeout=30, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"POST {endpoint} failed: {e}")
            if hasattr(response, 'text'):
                logger.error(f"Server response: {response.text[:200]}")
            return None
#ApiKeyChecker on base OpenRouterClient
class ApiKeyChecker(OpenRouterClient):
    #Base ApiKeyChecker __init__ setting
    def __init__(self,api_key):
        super().__init__(api_key)
        self.models_cache_file = "models_cache.json"
        self._models_cache = None
    #Endpoints checker
    #Status check
    def get_key_status(self) -> Optional[Dict[str, Any]]:
        #Check api-key status
        data = self.get_key_info('key')
        #if data is empty logging error
        if data is None:
            logger.error("Failed to get API key status")
            return None
        #parse important
        logger.info(f"API key check successful: {data.get('label', 'Unknown')}")
        return {
            'label': data.get('label', 'N/A'),
            'limit': data.get('limit', None),
            'usage': data.get('usage', 0),
            'is_free_tier': data.get('is_free_tier', True),
            'rate_limit': data.get('rate_limit', {}).get('requests', 'N/A'),
            'raw_data': data
        }
    #Get list with all models
    def get_all_models(self) -> Optional[list]:
        #Check status before check models
        data = self.get_key_status()
        if data is None:
            return None
        elif data.get('limit') is not None:
            logger.warning("API key has limit, but that's normal")
        elif not data.get('is_free_tier', True):
            logger.warning("API key is not on free tier")
            return None
        #If we have cache return
        if self._models_cache is not None:
            return self._models_cache
        data = self.get_key_info('models')
        if data is None:
            return None
        #Write cache in models_cache
        self._models_cache = data.get('data', [])
        return self._models_cache
    #Get only free models
    def get_free_models(self) -> list:
        models = self.get_all_models()
        if models is None:
            return []
        free_models = []
        for model in models:
            # Check id
            if model.get('id', '').endswith(':free'):
                free_models.append(model)
        return free_models
    #Post for models
    def chat_completion(self, model: str, prompt: str) -> Optional[str]:
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 10
        }
        response = self.post_key_info('chat/completions', payload)
        if response is None:
            return None
        try:
            return response['choices'][0]['message']['content']
        except (KeyError, IndexError):
            logger.error(f"Unexpected response format from {model}")
            return None
    #Check models free
    def check_free_models(self, prompt="Hey, write for me 1 word") -> Dict[str, Any]:
        free_models = self.get_free_models()
        if not free_models:
            logger.warning("No free models found")
            return {}
        results = {}
        for model in free_models:
            model_id = model.get('id')
            logger.info(f"Testing: {model_id}")
            response = self.chat_completion(model_id, prompt)
            results[model_id] = {
                'name': model.get('name', model_id),
                'status': 'OK' if response else 'FAIL',
                'response': response[:50] if response else None
            }
            time.sleep(0.5)
        return results
    #Async check all free models
    def check_free_models(self, prompt="Hey, write for me 1 word", max_workers=5) -> Dict[str, Any]:
        free_models = self.get_free_models()
        if not free_models:
            logger.warning("No free models found")
            return {}
        results = {}
        total = len(free_models)
        logger.info(f"Starting async check of {total} free models with {max_workers} workers")
        def _test_model(model: dict) -> Tuple[str, dict]:
            model_id = model.get('id')
            try:
                response = self.chat_completion(model_id, prompt)
                return model_id, {
                    'name': model.get('name', model_id),
                    'status': 'OK' if response else 'FAIL',
                    'response': response[:50] if response else None
                }
            except Exception as e:
                logger.error(f"Error testing {model_id}: {e}")
                return model_id, {
                    'name': model.get('name', model_id),
                    'status': 'ERROR',
                    'response': None
                }
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_model = {
                executor.submit(_test_model, model): model
                for model in free_models
            }
            completed = 0
            for future in as_completed(future_to_model):
                model = future_to_model[future]
                model_id = model.get('id')
                try:
                    result_id, result_data = future.result(timeout=45)
                    results[result_id] = result_data
                    completed += 1
                    logger.info(f"[{completed}/{total}] {result_id} - {result_data['status']}")
                except Exception as e:
                    logger.error(f"Unexpected error for {model_id}: {e}")
                    results[model_id] = {
                        'name': model.get('name', model_id),
                        'status': 'TIMEOUT/ERROR',
                        'response': None
                    }
        return results
    #Save results in json
    def save_results(self, results: Dict[str, Any], filename: str = None) -> None:
        if filename is None:
            filename = f"models_check_{time.strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        logger.info(f"Results saved to {filename}")
    #Saving working models in file
    def save_working_models(self, results: Dict[str, Any], filename: str = None) -> None:
        working = {
            model_id: data
            for model_id, data in results.items()
            if data.get('status') == 'OK'
        }
        if not working:
            logger.warning("No working models found to save")
            return
        if filename is None:
            filename = "working_models.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(working, f, indent=2, ensure_ascii=False)
        logger.info(f"Saved {len(working)} working models to {filename}")
if __name__ == "__main__":
    checker = ApiKeyChecker(API_KEY)
    results = checker.check_free_models()
    print(f"\n All Models: {len(results)}")
    working = [m for m, r in results.items() if r['status'] == 'OK']
    print(f"Working: {len(working)}")
    print(f"Not working: {len(results) - len(working)}")
    if results:
        checker.save_results(results)