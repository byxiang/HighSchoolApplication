from PIL import Image
im=Image.open("tmp_sz/longcheng_sz.png").convert("RGB")
W,H=im.size
n=4
for i in range(n):
    top=int(H*i/n); bot=int(H*(i+1)/n)
    c=im.crop((0,top,W,bot))
    c.save(f"tmp_sz/lc_{i}.jpg", quality=80)
print("done",W,H)
