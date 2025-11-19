import hashlib
import os
from io import BytesIO
import frappe
import qrcode
from barcode import Code128
from barcode.writer import SVGWriter

@frappe.whitelist(allow_guest=True)
def generate_barcode(item_code, barcode_type="Code128", width=0.4, height=None, scale=None):
    # Set up the directory path
    barcode_dir = "{}/public/files/barcode".format(frappe.local.site)

    # Ensure the directory exists
    if not os.path.exists(barcode_dir):
        try:
            os.makedirs(barcode_dir, exist_ok=True)
            os.chmod(barcode_dir, 0o775)
        except PermissionError:
            frappe.throw("Permission denied: Unable to create barcode directory.")
        except Exception as e:
            frappe.throw(f"Error creating directory: {str(e)}")

    filename = hashlib.md5(item_code.encode()).hexdigest()
    
    if barcode_type == "Code128":
        options = {
            'module_width': width,  # Width of each module (line)
            'quiet_zone': 10        # Quiet zone around the barcode
        }
        try:
            with open("{}/{}.svg".format(barcode_dir, filename), "wb") as f:
                Code128(str(item_code), writer=SVGWriter()).write(f, options)
            return "/files/barcode/{}.svg".format(filename)
        except PermissionError:
            frappe.throw("Permission denied while writing barcode file.")
        except Exception as e:
            frappe.throw(f"Error generating barcode: {str(e)}")
    else:
        frappe.throw("Barcode type not supported")

def generate_qr_code(item_code):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=1,
    )

    qr.add_data(item_code)
    qr.make(fit=True)

    img = qr.make_image(fill='black', back_color='white')

    # Set up the directory path
    barcode_dir = "{}/public/files/barcode".format(frappe.local.site)

    # Ensure the directory exists
    if not os.path.exists(barcode_dir):
        try:
            os.makedirs(barcode_dir, exist_ok=True)
            os.chmod(barcode_dir, 0o775)
        except PermissionError:
            frappe.throw("Permission denied: Unable to create QR code directory.")
        except Exception as e:
            frappe.throw(f"Error creating directory: {str(e)}")

    filename = hashlib.md5(item_code.encode()).hexdigest()
    
    try:
        img.save("{}/{}.png".format(barcode_dir, filename))
        return "/files/barcode/{}.png".format(filename)
    except PermissionError:
        frappe.throw("Permission denied while writing QR code file.")
    except Exception as e:
        frappe.throw(f"Error generating QR code: {str(e)}")
