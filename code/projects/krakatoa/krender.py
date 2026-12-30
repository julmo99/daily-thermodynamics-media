FIL = ('ship', 'erupt', 'dome', 'end', 'shipcov')
# ================================================================= render
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = float(os.environ.get('AT', .05)); cy.adaptive_min_samples = int(os.environ.get('MS', 0)); cy.use_denoising = os.environ.get('DN', 'BALANCED') != 'OFF'; cy.denoising_prefilter = os.environ.get('PF', 'FAST')
if cy.use_denoising: cy.denoising_quality = os.environ.get('DN', 'BALANCED')
cy.max_bounces = 6; cy.diffuse_bounces = 2; cy.glossy_bounces = 3; cy.transmission_bounces = 2; cy.transparent_max_bounces = 14; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 4
cy.max_bounces = 4; cy.diffuse_bounces = 1; cy.glossy_bounces = 2; cy.transparent_max_bounces = 10
if SHOT == 'glass': cy.max_bounces = 10; cy.transmission_bounces = 10; cy.glossy_bounces = 4
sc.render.use_persistent_data = True; sc.render.resolution_x = RX; sc.render.resolution_y = RX * 16 // 9; VT = os.environ.get('VT', 'Filmic' if SHOT in FIL else 'AgX'); sc.view_settings.view_transform = VT; sc.view_settings.exposure = float(os.environ.get('EX', {'blast': -.35}.get(SHOT, 0)))
try: sc.view_settings.look = {'AgX': 'AgX - Medium High Contrast', 'Filmic': 'Medium High Contrast'}.get(VT, 'None')
except Exception as ex: print(ex)
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95; N = int(round(DUR * FPS))
if '--proj' in sys.argv:
    for f in range(N): upd(f / FPS); bpy.context.view_layer.update()
    json.dump(PROJ, open(f'{HERE}/proj_{SHOT}.json', 'w')); sys.exit()
for f in range(F0, min(F1, N), STEP):
    fp = f'{OD}/{f:04d}.jpg'
    if os.path.exists(fp) and '--force' not in sys.argv: continue
    upd(f / FPS); bpy.context.view_layer.update(); t0 = time.time(); sc.render.filepath = fp; bpy.ops.render.render(write_still=True); print('F', f, N, round(time.time() - t0, 1), flush=True)
