import logging
import os
import sys
from datetime import datetime
from logging.handlers import RotatingFileHandler

USE_COLORS = sys.stdout.isatty()

# =========================================================
# ANSI COLORS
# =========================================================
class ANSI:
    RESET = "\033[0m" if USE_COLORS else ""
    BOLD = "\033[1m" if USE_COLORS else ""

    BLACK = "\033[30m" if USE_COLORS else ""
    RED = "\033[31m" if USE_COLORS else ""
    GREEN = "\033[32m" if USE_COLORS else ""
    YELLOW = "\033[33m" if USE_COLORS else ""
    BLUE = "\033[34m" if USE_COLORS else ""
    MAGENTA = "\033[35m" if USE_COLORS else ""
    CYAN = "\033[36m" if USE_COLORS else ""
    WHITE = "\033[37m" if USE_COLORS else ""

    BRIGHT_BLACK = "\033[90m" if USE_COLORS else ""
    BRIGHT_RED = "\033[91m" if USE_COLORS else ""
    BRIGHT_GREEN = "\033[92m" if USE_COLORS else ""
    BRIGHT_YELLOW = "\033[93m" if USE_COLORS else ""
    BRIGHT_BLUE = "\033[94m" if USE_COLORS else ""
    BRIGHT_MAGENTA = "\033[95m" if USE_COLORS else ""
    BRIGHT_CYAN = "\033[96m" if USE_COLORS else ""
    BRIGHT_WHITE = "\033[97m" if USE_COLORS else ""


# =========================================================
# LEVEL COLORS
# =========================================================
LEVEL_COLORS = {
    logging.DEBUG: ANSI.CYAN,
    logging.INFO: ANSI.GREEN,
    logging.WARNING: ANSI.YELLOW,
    logging.ERROR: ANSI.RED,
    logging.CRITICAL: ANSI.BOLD + ANSI.BRIGHT_RED,
}


# =========================================================
# PRETTY CONSOLE FORMATTER
# =========================================================
class PrettyFormatter(logging.Formatter):
    def format(self, record):
        timestamp = datetime.fromtimestamp(
            record.created
        ).strftime("%Y-%m-%d %H:%M:%S")

        level_color = LEVEL_COLORS.get(
            record.levelno,
            ANSI.WHITE,
        )

        level = (
            f"{level_color}"
            f"{record.levelname:<8}"
            f"{ANSI.RESET}"
        )

        logger_name = (
            f"{ANSI.MAGENTA}"
            f"{record.name}"
            f"{ANSI.RESET}"
        )

        location = (
            f"{ANSI.BLUE}"
            f"{record.filename}:{record.lineno}"
            f"{ANSI.RESET}"
        )

        message = record.getMessage()

        output = (
            f"{ANSI.BRIGHT_BLACK}{timestamp}{ANSI.RESET} "
            f"{level} "
            f"[{logger_name}] "
            f"{location} "
            f"➜ {message}"
        )

        if record.exc_info:
            output += "\n" + self.formatException(record.exc_info)

        return output


# =========================================================
# FILE FORMAT
# =========================================================
FILE_FORMAT = (
    "[%(asctime)s] "
    "[%(levelname)-8s] "
    "[%(name)s] "
    "[%(filename)s:%(lineno)d] "
    "%(message)s"
)

FILE_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


# =========================================================
# INTERNAL HELPERS
# =========================================================
def _ensure_dirs(log_dir):
    os.makedirs(log_dir, exist_ok=True)


def _make_file_handler(
    filepath,
    level,
    max_mb=10,
    backups=5,
):
    handler = RotatingFileHandler(
        filepath,
        maxBytes=max_mb * 1024 * 1024,
        backupCount=backups,
        encoding="utf-8",
    )

    handler.setLevel(level)

    handler.setFormatter(
        logging.Formatter(
            FILE_FORMAT,
            FILE_DATE_FORMAT,
        )
    )

    return handler


def _install_exception_hook(logger):
    def handle_exception(exc_type, exc_value, exc_traceback):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(
                exc_type,
                exc_value,
                exc_traceback,
            )
            return

        logger.critical(
            "UNCAUGHT EXCEPTION",
            exc_info=(
                exc_type,
                exc_value,
                exc_traceback,
            ),
        )

    sys.excepthook = handle_exception


def _print_startup_banner(logger):
    line = "═" * 70

    logger.info(line)
    logger.info("LOGGING SYSTEM INITIALIZED")
    logger.info(f"Python  : {sys.version.split()[0]}")
    logger.info(f"PID     : {os.getpid()}")
    logger.info(f"Log Dir : {os.path.abspath('logs')}")
    logger.info(line)


# =========================================================
# PUBLIC LOGGER ACCESS
# =========================================================
def get_logger(name=None):
    return logging.getLogger(name)


# =========================================================
# MAIN SETUP FUNCTION
# =========================================================
def setup_logging(
    log_dir="logs",
    console_level=logging.DEBUG,
    root_level=logging.DEBUG,
):
    """
    One-line setup:

        setup_logging()

    Creates:
        logs/debug.log   -> EVERYTHING
        logs/general.log -> root logger level+
        logs/errors.log  -> ERROR+

    Features:
        - beautiful colored console logging
        - rotating log files
        - uncaught exception logging
        - duplicate-handler protection
        - startup diagnostics
    """

    _ensure_dirs(log_dir)

    root_logger = logging.getLogger()

    # Prevent duplicate handlers
    root_logger.handlers.clear()

    # Root captures EVERYTHING
    root_logger.setLevel(logging.DEBUG)

    # =====================================================
    # CONSOLE
    # =====================================================
    console_handler = logging.StreamHandler()

    console_handler.setLevel(console_level)

    console_handler.setFormatter(
        PrettyFormatter()
    )

    # =====================================================
    # DEBUG.LOG
    # =====================================================
    debug_handler = _make_file_handler(
        filepath=os.path.join(
            log_dir,
            "debug.log",
        ),
        level=logging.DEBUG,
        max_mb=25,
        backups=10,
    )

    # =====================================================
    # GENERAL.LOG
    # =====================================================
    general_handler = _make_file_handler(
        filepath=os.path.join(
            log_dir,
            "general.log",
        ),
        level=root_level,
        max_mb=10,
        backups=5,
    )

    # =====================================================
    # ERRORS.LOG
    # =====================================================
    error_handler = _make_file_handler(
        filepath=os.path.join(
            log_dir,
            "errors.log",
        ),
        level=logging.ERROR,
        max_mb=10,
        backups=10,
    )

    # =====================================================
    # REGISTER HANDLERS
    # =====================================================
    root_logger.addHandler(console_handler)
    root_logger.addHandler(debug_handler)
    root_logger.addHandler(general_handler)
    root_logger.addHandler(error_handler)

    # =====================================================
    # QUIET COMMON SPAM LIBRARIES
    # =====================================================
    logging.getLogger("urllib3").setLevel(
        logging.WARNING
    )

    logging.getLogger("asyncio").setLevel(
        logging.WARNING
    )

    logging.getLogger("matplotlib").setLevel(
        logging.WARNING
    )

    # =====================================================
    # EXCEPTION HOOK
    # =====================================================
    _install_exception_hook(root_logger)

    # =====================================================
    # STARTUP BANNER
    # =====================================================
    _print_startup_banner(root_logger)

    return root_logger


# =========================================================
# DEMO / TEST
# =========================================================
if __name__ == "__main__":
    setup_logging()

    logger = get_logger("demo")

    logger.debug("Debug message")
    logger.info("Info message")
    logger.warning("Warning message")
    logger.error("Error message")

    try:
        1 / 0
    except Exception:
        logger.exception("Something exploded")
