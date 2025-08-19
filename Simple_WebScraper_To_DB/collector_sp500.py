import time
import subprocess

CMD = ["python", "sp500_yahoo_api.py"]  # or switch to "sp500_yahoo_html.py"

def main():
    while True:
        try:
            subprocess.run(CMD, check=True)
        except Exception as e:
            print("Run failed:", e)
        time.sleep(60)  # every minute

if __name__ == "__main__":
    main()
