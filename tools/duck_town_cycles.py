"""CPU Cycles adapter for In This Town: I'm Fine!"""
from pathlib import Path

original = Path(__file__).resolve().parents[1] / 'bounce' / 'render' / 'blender_render.py'
source = original.read_text(encoding='utf8')
needle = 'scene.render.engine = "BLENDER_EEVEE"'
assert source.count(needle) == 1
replacement = '''scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.cycles.use_adaptive_sampling = False
scene.cycles.max_bounces = 2
scene.cycles.diffuse_bounces = 1
scene.cycles.glossy_bounces = 1
scene.cycles.transmission_bounces = 0
scene.cycles.volume_bounces = 0
scene.cycles.transparent_max_bounces = 1
scene.cycles.sample_clamp_indirect = 2.0
scene.render.threads_mode = "FIXED"
scene.render.threads = 2
try:
    scene.render.use_persistent_data = True
except Exception:
    pass'''
source = source.replace(needle, replacement)
exec(compile(source, str(original), 'exec'), {'__file__': str(original), '__name__': '__main__'})
