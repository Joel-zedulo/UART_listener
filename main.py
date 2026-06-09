import serial
import logging
from src.utils import set_device, find_device, raw_hex_extract
from src.logging_utils import setup_logging

setup_logging()

device   = find_device("ttl232") or set_device()
logging.info(f"Communication Device: {device}")

baudrate = 46080

with serial.Serial(device, baudrate=baudrate,
    parity=serial.PARITY_NONE, stopbits=serial.STOPBITS_ONE,
    bytesize=serial.EIGHTBITS, timeout=1) as uart:

	logging.info(f"Requested/active baud rate: {uart.baudrate}\n\n")

	while True:
		data = uart.read(uart.in_waiting or 1)  # read one byte

		if data:
			print(chr(data[0]), end='', flush=True)
