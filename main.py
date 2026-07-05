#!/usr/bin/env python3
import argparse
import sys
import os
from typing import Dict, Any
#Path for import
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))
try:
    from openrouter_checker import ApiKeyChecker, logger, API_KEY
except ImportError as e:
    print(f"Import error: {e}")
    print("Ensure that the file core/openrouter_checker.py exists and contains the ApiKeyChecker class.")
    sys.exit(1)
#conf colors
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    PURPLE = '\033[95m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    END = '\033[0m'
#banner
def print_banner():
    banner = f"""
{Colors.RED}{Colors.BOLD}
⠀⠀⠀⠀⠀⠀ ⢀⣤⣤⣤⣄⣀⣠⣤⣤⣄⡀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⣰⠟⠁⠀⠀⠀⠉⠉⠀⠀⠀⠈⠛⢷⡄⠀⠀⠀⠀⠀
⠀⠀⢀⣴⠾⠃⠀⠀⣾⣿⣷⡄⠀⢠⣾⣿⣷⡄⠈⣿⣤⣄⡀⠀⠀
⠀⢰⡟⠁⠀⣀⡀⠘⣿⣿⣿⡇⠀⢸⣿⣿⣿⠃⠀⠀⠀⠈⢻⣆⠀
⠀⣿⡇⠀⣼⣿⣿⡄⠈⠛⠛⠁⠀⠀⠙⠉⠁⠀⣠⣶⣦⡀⠀⣿⠀
⠀⣿⡇⠀⠸⣿⣿⠇⠀⠀⣠⣾⣿⣿⣦⠀⠀⢸⣿⣿⣿⠇⠀⣿⠀❤ OpenRouter Model Checker ❤
⠀⢸⣇⠀⠀⠈⠁⠀⣠⣶⣿⣿⣿⣿⣿⣧⣄⠈⠛⠛⠋⠀⣼⠃⠀❤ by CLASHSSD ❤ 
⠀⠀⢿⡄⠀⠀⠀⢸⣿⣿⣿⣿⣿⣿⣿⣿⣿⡇⠀⠀⠀⣼⡏⠀⠀
⠀⠀⠈⣿⡀⠀⠀⠈⠻⠿⠟⠛⠛⠻⠿⠿⠟⠃⠀⠀⢸⣿⠀⠀⠀
⠀⠀⠀ ⣽⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀ ⢸⡟⠀⠀⠀
⠀ ⠀⠀⣿⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⡇{Colors.END}

{Colors.CYAN}{Colors.BOLD}         OpenRouter Model Checker {Colors.END}
{Colors.DIM}         Checking availability of free models{Colors.END}

{Colors.DIM}[*] https://openrouter.ai | https://github.com/clashssd{Colors.END}

{Colors.GREEN}    +---[API Status]---+
    |  {Colors.CYAN}Target: OpenRouter API{Colors.GREEN}  |
    |  {Colors.CYAN}Status: Ready{Colors.GREEN}           |
    +------------------+

{Colors.END}"""
    print(banner)
#functions for uotput
def print_header(text: str, color: str = Colors.CYAN):
    print(f"\n{color}{Colors.BOLD}[+] {text}{Colors.END}")
def print_success(text: str):
    print(f"{Colors.GREEN}[+] {text}{Colors.END}")
def print_error(text: str):
    print(f"{Colors.RED}[-] {text}{Colors.END}")
def print_warning(text: str):
    print(f"{Colors.YELLOW}[!] {text}{Colors.END}")
def print_info(text: str):
    print(f"{Colors.BLUE}[*] {text}{Colors.END}")
def print_debug(text: str):
    print(f"{Colors.DIM}[.] {text}{Colors.END}")
def print_key_value(key: str, value: str, color: str = Colors.CYAN):
    print(f"{Colors.DIM}  |{Colors.END} {color}{key}:{Colors.END} {value}")
def print_table(results: Dict[str, Any]) -> None:
    if not results:
        print_warning("No results")
        return
    total = len(results)
    working = [r for r in results.values() if r.get('status') == 'OK']
    print_header("Verification statistics", Colors.BLUE)
    print(f"{Colors.DIM}  +{'-' * 40}+{Colors.END}")
    print_key_value("Total models", str(total))
    print_key_value("Working", f"{Colors.GREEN}{len(working)}{Colors.END}", Colors.GREEN)
    print_key_value("Not working", f"{Colors.RED}{total - len(working)}{Colors.END}", Colors.RED)
    print(f"{Colors.DIM}  +{'-' * 40}+{Colors.END}")
    if working:
        print_header("Working models found", Colors.GREEN)
        print(f"{Colors.DIM}  +{'-' * 60}+{Colors.END}")
        for i, (model_id, data) in enumerate(results.items(), 1):
            if data.get('status') == 'OK':
                print(f"  {Colors.DIM}|{Colors.END} {Colors.GREEN}{i:2}. ✅{Colors.END} {Colors.CYAN}{model_id}{Colors.END}")
                if data.get('response'):
                    print(f"  {Colors.DIM}|{Colors.END}    {Colors.DIM}└─ 💬{Colors.END} {data['response'][:60]}...")
        print(f"{Colors.DIM}  +{'-' * 60}+{Colors.END}")
    failed = [r for r in results.values() if r.get('status') != 'OK']
    if failed:
        print_header("Unavailable models", Colors.RED)
        print(f"{Colors.DIM}  +{'-' * 60}+{Colors.END}")
        for i, (model_id, data) in enumerate(results.items(), 1):
            if data.get('status') != 'OK':
                status_text = data.get('status', 'UNKNOWN')
                print(f"  {Colors.DIM}|{Colors.END} {Colors.RED}{i:2}. ❌{Colors.END} {Colors.YELLOW}{model_id}{Colors.END}")
                print(f"  {Colors.DIM}|{Colors.END}    {Colors.DIM}└─ Status:{Colors.END} {Colors.RED}{status_text}{Colors.END}")
        print(f"{Colors.DIM}  +{'-' * 60}+{Colors.END}")
#Main functions
def main():
    parser = argparse.ArgumentParser(
        description="OpenRouter Model Checker — Checking model availability",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
{Colors.CYAN}{Colors.BOLD}Usage examples:{Colors.END}

  {Colors.GREEN}python main.py --check{Colors.END}              Check all models
  {Colors.GREEN}python main.py --list{Colors.END}               Show working models from the cache
  {Colors.GREEN}python main.py --test MODEL_ID{Colors.END}      Check a specific model
  {Colors.GREEN}python main.py --api-key{Colors.END}            Show API key status
  {Colors.GREEN}python main.py --models{Colors.END}             Show all available models
  {Colors.GREEN}python main.py --help{Colors.END}               Show help

{Colors.DIM}[+] Options: --workers N   Number of threads (default: 5){Colors.END}
        """
    )
    # Command-line arguments
    parser.add_argument(
        '--check',
        action='store_true',
        help='Check out all free models'
    )
    parser.add_argument(
        '--list',
        action='store_true',
        help='Show working models from the cache'
    )
    parser.add_argument(
        '--test',
        metavar='MODEL_ID',
        type=str,
        help='Check a specific model'
    )
    parser.add_argument(
        '--update',
        action='store_true',
        help='Update working model cache'
    )
    parser.add_argument(
        '--api-key',
        action='store_true',
        help='Show API key status'
    )
    parser.add_argument(
        '--models',
        action='store_true',
        help='Show all available models'
    )
    parser.add_argument(
        '--workers',
        type=int,
        default=5,
        help='Number of parallel threads (default: 5)'
    )
    args = parser.parse_args()
    # if not arg
    if not any(vars(args).values()):
        parser.print_help()
        return 0
    # Write banner
    print_banner()
    # Check API key
    if not API_KEY:
        print_error("API_KEY не найден в .env файле")
        print_info("Create a .env file with the following content: OPENROUTER_KEY=sk-or-v1-xxx")
        return 1
    # Create an instance of the validator.
    checker = ApiKeyChecker(API_KEY)
    # Executing the command.
    try:
        if args.check or args.update:
            return cmd_check(checker, args.workers)
        elif args.list:
            return cmd_list()
        elif args.test:
            return cmd_test(checker, args.test)
        elif args.api_key:
            return cmd_api_key(checker)
        elif args.models:
            return cmd_models(checker)
        else:
            parser.print_help()
            return 0
    except KeyboardInterrupt:
        print_warning("Operation interrupted by the user")
        return 130
    except Exception as e:
        print_error(f"Error: {e}")
        return 1
if __name__ == "__main__":
    sys.exit(main())