"""Raster PDF → bounded crops → OCR → strict types → cross-check → durable inbox."""
from io import BytesIO
from contextlib import closing
from pathlib import Path
import re
import sqlite3
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont, ImageOps
from pydantic import BaseModel, ConfigDict, Field


class Row(BaseModel):
    model_config = ConfigDict(strict=True,extra="forbid")
    qty: int = Field(gt=0)
    price: int = Field(ge=0)
    amount: int = Field(ge=0)


def pdf(path, values):
    im = Image.new("RGB",(1240,800),"white")
    draw = ImageDraw.Draw(im)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",54)
    draw.text((46,30),"INVOICE  /  QUANTITY   PRICE   TOTAL",fill="black",
              font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",32))
    for i,v in enumerate(values):
        x,y = cell(i)
        draw.text((x+40,y+10),str(v),font=font,fill="black")
    for i,label in enumerate(["VAT","VND"]):
        draw.text((500,400+i*130),label,font=font,fill="black")
    im.save(path,"PDF",resolution=150,quality=98)


def cell(i):
    return (50+380*(i%3),130+130*(i//3)) if i < 6 else (810,390+130*(i-6))


def read(path):
    data = subprocess.check_output(["pdftoppm","-singlefile","-r","150","-png",str(path)],timeout=15)
    image = Image.open(BytesIO(data)).convert("L")
    fields = []
    for i in range(8):
        x,y = cell(i)
        crop = ImageOps.autocontrast(image.crop((x,y,x+350,y+100)))
        buf = BytesIO()
        crop.save(buf,format="PNG")
        result = subprocess.run(["tesseract","stdin","stdout","--psm","7","-l","eng",
                                 "-c","tessedit_char_whitelist=0123456789"],
                                input=buf.getvalue(),capture_output=True,check=True,timeout=10)
        fields.append(result.stdout.decode().strip())
    return fields


def validate(fields):
    if len(fields)!=8 or not all(re.fullmatch("[0-9]{1,9}",s) for s in fields):
        return "review_shape"
    values = list(map(int,fields))
    try:
        rows = [Row(qty=values[n],price=values[n+1],amount=values[n+2]) for n in (0,3)]
    except ValueError:
        return "review_type"
    if sum(r.amount for r in rows)+values[-2]!=values[-1]:
        return "review_total"
    if any(r.amount!=r.qty*r.price for r in rows):
        return "review_line"
    return "accepted"


def run(out):
    cases = {"valid":[2,500,1000,1,300,300,130,1430],
             "offset":[2,500,900,1,300,400,130,1430],
             "missing":[2,500,1000,1,300,300,130,""]}
    report = {}
    with tempfile.TemporaryDirectory() as tmp, closing(sqlite3.connect(Path(tmp)/"inbox")) as db:
        db.execute("CREATE TABLE invoices(source_id TEXT PRIMARY KEY,total INTEGER NOT NULL)")
        for key,values in cases.items():
            path = out / f"D3-{key}.pdf"
            pdf(path,values)
            observed = read(path)
            status = validate(observed)
            print("OCR",key,observed,status)
            report[key] = dict(fields=observed,correct=sum(str(a)==b for a,b in zip(values,observed)),
                               decision=status)
            if status=="accepted":
                for attempt in range(2):
                    with db:
                        db.execute("INSERT INTO invoices VALUES (?,?) ON CONFLICT DO NOTHING",
                                   (key,int(observed[-1])))
        ledger = db.execute("SELECT * FROM invoices").fetchall()
        assert ledger==[("valid",1430)], ledger
        assert report["offset"]["decision"]=="review_line"
        assert report["missing"]["decision"]=="review_shape"
        report["ledger"]=ledger
    return report
