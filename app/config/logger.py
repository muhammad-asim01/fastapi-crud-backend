import logging
import sys


def setup_logger(name: str = "notes_api") -> logging.Logger:
    try:
        """Configures a console-only logger instance."""

        logger = logging.getLogger(name)

        # prevent doublicate logging
        if logger.hasHandlers():
            return logger

        # set base logger
        logger.setLevel(logging.INFO)

        # Scannable terminal layout
        log_format = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(filename)s:%(lineno)d - %(message)s | Time taken: %(time_taken)s seconds",
            datefmt="%H:%M:%S",
        )

        # Console Handler only (Outputs directly to the running terminal)
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(log_format)
        logger.addHandler(console_handler)

        return logger

    except Exception as e:
        raise Exception(f"Error setting up logger: {e}")



logger = setup_logger()

logger.info("Logger setup complete")