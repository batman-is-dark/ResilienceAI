import shutil
import os

src_fav = r'C:\Users\afnus\.gemini\antigravity\brain\414b5b1b-7c23-4009-9db8-bebf713c754e\favicon_icon_1766168204944.png'
dst_fav = r'c:\Users\afnus\Downloads\businesres\frontend\assets\favicon.png'
src_hero = r'C:\Users\afnus\.gemini\antigravity\brain\414b5b1b-7c23-4009-9db8-bebf713c754e\hero_visual_1766168188485.png'
dst_hero = r'c:\Users\afnus\Downloads\businesres\frontend\assets\hero_visual.png'

try:
    shutil.copy(src_fav, dst_fav)
    print(f'Copied fav to {dst_fav}')
    shutil.copy(src_hero, dst_hero)
    print(f'Copied hero to {dst_hero}')
except Exception as e:
    print(f'Error: {e}')
