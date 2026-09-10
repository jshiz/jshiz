#!/usr/bin/env python3
from pathlib import Path
import subprocess
ROOT=Path(__file__).resolve().parents[1]
for name in ['header','header-mobile']:
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','12',
                    '-i',str(ROOT/'.frames'/name/'%04d.png'),
                    '-filter_complex','[0:v]split[a][b];[a]palettegen=max_colors=128:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle',
                    '-loop','0',str(ROOT/'assets'/f'{name}.gif')],check=True)
    print(name, (ROOT/'assets'/f'{name}.gif').stat().st_size, 'bytes')
