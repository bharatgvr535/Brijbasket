import barcode
from barcode.writer import ImageWriter
import os

output_dir = "barcodes"
os.makedirs(output_dir, exist_ok=True)

start_number = 100001
count = 100   # generate 100 barcodes

for i in range(count):
    code = str(start_number + i)
    barcode_class = barcode.get_barcode_class("code128")
    barcode_obj = barcode_class(code, writer=ImageWriter())
    barcode_obj.save(f"{output_dir}/{code}")

print("Bulk barcodes generated successfully.")
