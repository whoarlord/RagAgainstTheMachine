from src import CLI
import fire
from dotenv import load_dotenv

if __name__ == '__main__':
    load_dotenv()
    fire.Fire(CLI)
