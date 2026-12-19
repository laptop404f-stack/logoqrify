import qrcode,random,io,base64
from  PIL import Image,ImageDraw

def make_qrcode(qr_type,input_data,password=None,fill_color="black",back_color="white",logo_file=None):

    if qr_type == "link":
        add_data = input_data
    elif qr_type == "phone":
        add_data = f"tel:{input_data}"
    elif qr_type == "whatsapp":
        add_data = f"https://wa.me/{input_data}"
    elif qr_type == "wifi":
        add_data = f"WIFI:T:WPA;S:{input_data};P:{password};;"
    elif qr_type == "text":
        add_data = input_data

    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_H,box_size=10,border=4)
    qr.add_data(add_data)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color=fill_color,back_color=back_color).convert("RGBA")
    if logo_file is not None:
        image = Image.open(logo_file).convert("RGBA")
        qr_w, qr_h = qr_img.size
        logo_size = int(qr_w * 0.25)
        image = image.resize((logo_size,logo_size))

        big = logo_size * 4 
        mask = Image.new("L", (big,big),0)
        ImageDraw.Draw(mask).ellipse((0,0,big, big),fill=255)
        mask = mask.resize((logo_size,logo_size),Image.LANCZOS)
        pad_size = logo_size + 10
        big_pad = pad_size * 4 
        badge = Image.new("RGBA",(big_pad,big_pad), (0,0,0,0))
        ImageDraw.Draw(badge).ellipse((0,0,big_pad,big_pad),fill=(255,255,255,255))
        badge = badge.resize((pad_size,pad_size), Image.LANCZOS)
        badge.paste(image,(5,5),mask)

        pos_x = (qr_w - logo_size) //2
        pos_y = (qr_h - logo_size) //2
        qr_img.paste(badge,(pos_x,pos_y),badge)
        
    buf = io.BytesIO()
    qr_img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")