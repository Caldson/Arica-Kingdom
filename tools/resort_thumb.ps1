from PIL import Image, ImageDraw
im = Image.new("RGB", (600, 600), (20, 90, 150))
d = ImageDraw.Draw(im)
d.rectangle([0, 300, 600, 600], fill=(35, 120, 180))          # sea
d.ellipse([-80, 330, 680, 780], fill=(238, 220, 160))          # island sand
d.ellipse([40, 380, 560, 560], fill=(70, 160, 80))             # grass
for x in (150, 320, 470):
    d.rectangle([x-6, 330, x+6, 470], fill=(110, 75, 40))
    for a in (-40, 0, 40):
        d.line([x, 340, x+a*2, 300], fill=(30, 120, 50), width=10)
d.rectangle([70, 120, 530, 210], fill=(255, 255, 255))
d.text((110, 145), "APRICTRA", fill=(20, 90, 150))
d.text((110, 175), "RESORT ISLAND 750 VTX", fill=(20, 90, 150))
im.save("assets/arica-kingdom-dlc-resort-island.png")
print("thumb")
