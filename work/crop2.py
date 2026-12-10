from PIL import Image, ImageDraw
jobs1 = [('work/dimg/d1.png', 470, 585), ('work/dimg/d1.png', 1020, 1145),
         ('work/dimg/d3.png', 555, 675), ('work/dimg/d3.png', 655, 750),
         ('work/dimg/d4.png', 300, 420)]
jobs2 = [('work/dimg/d5.png', 520, 630), ('work/dimg/d8.png', 170, 275),
         ('work/dimg/d8.png', 500, 620), ('work/dimg/d6.png', 780, 900)]

def sheet(jobs, out):
    ims = []
    for src, y0, y1 in jobs:
        im = Image.open(src)
        c = im.crop((140, y0, 730, min(y1, im.height)))
        c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
        ims.append(c)
    W = max(i.width for i in ims)
    H = sum(i.height for i in ims) + 6 * (len(ims) - 1)
    canvas = Image.new('RGB', (W, H), 'white')
    y = 0
    for i in ims:
        canvas.paste(i, (0, y))
        y += i.height + 6
    canvas.save(out)
    print(out, canvas.size)

sheet(jobs1, 'work/dimg/s1.png')
sheet(jobs2, 'work/dimg/s2.png')
