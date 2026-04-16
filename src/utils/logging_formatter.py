import logging
from rich.logging import RichHandler
from os import getenv
from datetime import datetime

logger = logging.getLogger(__name__)

shell_handler = RichHandler(markup=True,
                            omit_repeated_times=False,
                            log_time_format="[%d/%m/%y %H:%M:%S]")

logger.setLevel(getenv('LOGLEVEL'))
shell_handler.setLevel(getenv('LOGLEVEL'))

fmt_shell = '%(message)s'
fmt_file = '%(levelname)s %(asctime)s \
                [%(filename)s:%(funcName)s:%(lineno)d] %(message)s'

shell_formatter = logging.Formatter(fmt_shell)
file_formatter = logging.Formatter(fmt_file)

shell_handler.setFormatter(shell_formatter)

logger.addHandler(shell_handler)
logger.propagate = False
