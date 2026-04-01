from PIL import Image
import os
import glob

def clean_magenta(path):
    print(f"Cleaning {path}...")
    try:
        img = Image.open(path).convert("RGBA")
        datas = img.getdata()
        newData = []
        
        for item in datas:
            # AI outputs fuzzy colored edges, we use a tolerance to strip all magenta-ish pixels
            if item[0] > 180 and item[1] < 80 and item[2] > 180:
                newData.append((255, 255, 255, 0)) # transparent
            else:
                newData.append(item)
                
        img.putdata(newData)
        img.save(path, "PNG")
        print(f"Success on {path}!")
    except Exception as e:
        print(f"Failed to clean {path}: {e}")

if __name__ == "__main__":
    for f in glob.glob("assets/images/*.png"):
        if "background" not in f:
            clean_magenta(f)
