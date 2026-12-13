"""OpenVideo Studio: render scripted photo videos with FFmpeg."""
import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import textwrap


def timestamp(seconds):
    ms = round(seconds * 1000)
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'


def validate(project):
    width, height = project.get('width', 1080), project.get('height', 1350)
    fps = project.get('fps', 30)
    if any(type(x) is not int or x <= 0 for x in (width, height, fps)) or width % 2 or height % 2 or width > 4096 or height > 4096 or fps > 60:
        raise ValueError('Use even dimensions up to 4096 and an integer fps between 1 and 60.')
    scenes = project.get('scenes')
    if not isinstance(scenes, list) or not scenes:
        raise ValueError('At least one scene is required.')
    for scene in scenes:
        duration = scene.get('duration')
        if not isinstance(duration, (float, int)) or isinstance(duration, bool) or not math.isfinite(duration) or not 0.1 <= duration <= 600:
            raise ValueError('Scene duration must be between 0.1 and 600 seconds.')
        if not isinstance(scene.get('image'), str) or not scene['image']:
            raise ValueError('Each scene requires an image path.')
        if not isinstance(scene.get('caption', ''), str):
            raise ValueError('Caption must be text.')
        if scene.get('motion', 'in') not in ('in', 'out', 'still'):
            raise ValueError('Motion must be in, out or still.')
    return width, height, fps


def captions(scenes, fps):
    elapsed = 0
    chunks = []
    for scene in scenes:
        end = elapsed + max(1, round(scene['duration'] * fps)) / fps
        caption = scene.get('caption', '').strip()
        if caption:
            safe_text = '\n'.join(textwrap.wrap(caption, width=38))
            chunks.append(f'{len(chunks)+1}\n{timestamp(elapsed)} --> {timestamp(end)}\n{safe_text}\n')
        elapsed = end
    return '\n'.join(chunks)


def run(args, cwd=None):
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-nostdin', '-y', *map(str,args)], check=True, cwd=cwd)


def render(project_path, output):
    if not shutil.which('ffmpeg'):
        raise RuntimeError('FFmpeg not found on PATH. Install FFmpeg with libx264 and libass.')
    project_path = Path(project_path).resolve()
    output = Path(output).resolve()
    if output.suffix.lower() != '.mp4':
        raise ValueError('Output must use the .mp4 extension.')
    project = json.loads(project_path.read_text(encoding='utf-8'))
    w, h, fps = validate(project)
    base = project_path.parent
    scenes = project['scenes']
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='openvideo-') as folder:
        tmp = Path(folder)
        lines = []
        total_frames = 0
        for i, scene in enumerate(scenes):
            source = (base / scene['image']).resolve()
            if not source.is_file():
                raise FileNotFoundError(source)
            frames = max(1, round(scene['duration'] * fps))
            total_frames += frames
            step = .12 / max(1, frames - 1)
            motion = scene.get('motion', 'in')
            zoom = {'in': f'1+on*{step}', 'out': f'1.12-on*{step}', 'still': '1'}[motion]
            vf = (f'scale={w*2}:{h*2}:force_original_aspect_ratio=increase,crop={w*2}:{h*2},'
                  f"zoompan=z='{zoom}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={frames}:s={w}x{h}:fps={fps},setsar=1")
            name = f'scene-{i:04}.mp4'
            run(['-i', source, '-vf', vf, '-frames:v', frames, '-an', '-c:v','libx264','-preset','fast','-pix_fmt','yuv420p', '-threads','2', name], cwd=tmp)
            lines.append(f"file '{name}'\n")
        (tmp/'concat.txt').write_text(''.join(lines), encoding='utf-8')
        srt = captions(scenes, fps)
        (tmp/'captions.srt').write_text(srt, encoding='utf-8')
        args = ['-f','concat','-safe','1','-i','concat.txt']
        if project.get('audio'):
            audio = (base/project['audio']).resolve()
            if not audio.is_file():
                raise FileNotFoundError(audio)
            args += ['-i', audio, '-map','0:v:0','-map','1:a:0','-af','apad','-c:a','aac','-b:a','192k']
        else:
            args += ['-map','0:v:0','-an']
        if srt and project.get('burn_captions', True):
            args += ['-vf', "subtitles=captions.srt:force_style='FontName=DejaVu Sans,FontSize=19,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Alignment=2,MarginV=28'", '-c:v','libx264','-preset','fast','-crf','19','-threads','2']
        else:
            args += ['-c:v','copy']
        args += ['-t', f'{total_frames/fps:.9f}', '-pix_fmt','yuv420p','-movflags','+faststart', 'result.mp4']
        run(args, cwd=tmp)
        shutil.copyfile(tmp/'result.mp4', output)
        if srt:
            output.with_suffix('.srt').write_text(srt, encoding='utf-8')
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', help='JSON project file')
    parser.add_argument('-o','--output', default='video.mp4')
    args = parser.parse_args()
    try:
        print(render(args.project,args.output))
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f'Error: {exc}\n')

if __name__ == '__main__':
    main()
