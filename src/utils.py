from serial.tools.list_ports import comports
import os
import logging

def find_device(desc=""):
    """
    Returns only the first ttl232 device found connected to the computer.
    Useful if you know you there can only be one.
    """
    device_list = comports()

    for device_entry in device_list:
        if desc in device_entry.description.lower():
            return device_entry.device

def set_device():
    device_list = comports()

    input_device_valid = False

    while not input_device_valid:
        try:
            os.system("clear || cls")
            input_device_no = input(f"Pick a Device from the list below:"
                             + "".join([f"\n{i}.{dev}" for i,dev in enumerate(device_list, start=1)])
                             + '\n')

            assert input_device_no.isdigit(), f"'{input_device_no}' is not a digit"
            assert 1 <= int(input_device_no) <= len(device_list), f"'{input_device_no}' is not in the range 1 to {len(device_list)}"

            input_device_valid = True
        except AssertionError as e:
            os.system("clear || cls")
            logging.warning(f"HEY!! Stop giving me bad input...:\n {e}")
            input("Press ENTER to continue...")
        except Exception as e:
            logging.error(e, exc_info=True)
    os.system("clear || cls")

    device_entry = device_list[int(input_device_no)-1]

    print(dir(device_entry))

    print(device_entry.description)

    return device_entry.device

def raw_hex_extract(hex_filepath):
    """
    Reads a raw hex file,
    Returns an array of raw hex data as integers
    """
    with open(hex_filepath, "r") as hex_fptr:
        hex_file_words = hex_fptr.read().split()

    hex_strings = list(filter(lambda x: not x.startswith('@'), hex_file_words))

    return [int(hex_string, 16) for hex_string in hex_strings]
