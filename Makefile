# Define variables
VENV = venv
PYTHON = $(VENV)/bin/python3
PIP = $(VENV)/bin/pip
BAUD ?= 46080

# Default target: set up everything
all: venv install

# Create virtual environment
venv:
	python3 -m venv $(VENV)

# Install dependencies from requirements.txt
install: venv
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

# Run your main script (assuming it will be main.py)
run:
	$(PYTHON) main.py -d /dev/ttyUSB0 -b $(BAUD)

listen:
	$(PYTHON) main.py -d /dev/ttyUSB0 -b $(BAUD)

# Clean up environment and cache
clean:
	rm -rf $(VENV)
	find . -type d -name "__pycache__" -exec rm -rf {} +

.PHONY: all venv install run clean
