"""日志工具"""
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from datetime import datetime

LOGS_DIR = Path(__file__).resolve().parent.parent / "logs"
LOGS_DIR.mkdir(parents=True, exist_ok=True)


def setup_logger(name: str = "ai_reader"):
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # 按日期文件
    log_file = LOGS_DIR / f"{datetime.now().strftime('%Y-%m-%d')}.log"
    handler = RotatingFileHandler(log_file, maxBytes=5 * 1024 * 1024, backupCount=7, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    logger.addHandler(handler)

    # 控制台
    console = logging.StreamHandler()
    console.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    logger.addHandler(console)

    return logger


logger = setup_logger()
