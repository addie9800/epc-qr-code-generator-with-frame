# EPC QR-Code Generator (with custom frame text)

This is a simple script, that allows you to create EPC QR-Codes for SEPA payments.
I couldn't find any online service that allows you to create these QR-Codes for free and include a custom frame text.
This script is just a simple implementation of the EPC QR-Code (V2) standard.

## Usage

1. Install the required libraries:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the script:
   ```bash
   python epc_qr_generator.py
   ```
3. Follow the prompts to enter the payment details.
4. The script will generate a QR code image file in the current directory.

## Further Development

I don't really plan on maintaining this project at the moment, but if you want to contribute, feel free to fork the repository and create a pull request.
Also, if you have any suggestions, feel free to open an issue and if I have time, I will look into it and maybe implement it.