# Development status and roadmap

**Status snapshot: 9 December 2026.** The released Mathematica v5.2 preprocessing and detection workflow remains the canonical scientific reference. The Python port is a development candidate, not an installed production release. The intended OFV engine is the separate [modular 2WCF-SVD solver](https://github.com/pienins/Optical-flow-svd-and-fourier-filtering/tree/adb408042bb48e24332af18d7a2670d31fcc5433). No new experimental displacement field has yet been computed by the coupled pipeline.

![Planned two-language and multidimensional development architecture, not measured data](../assets/development-roadmap.svg)

*Original conceptual schematic, not an experimental image or a result of flow reconstruction.*

## Current qualification

| Capability | Mathematica | Python development candidate |
| --- | --- | --- |
| TIFF ingestion, ordering, crop | Released v5.2 workflow | Exact 100-frame historical crop and lossless single-page TIFF interchange regression |
| Temporal projections | Native helper, sample SD; singleton-chunk hazard | Full-field Float64 streaming reference qualified; Linux NumPy/SciPy candidate passes manufactured tests |
| Default top-hat | Native DiskMatrix[5] | 97-element footprint, opening and subtraction exactly matched on held-out full frame |
| Intensity adjustment | Native ImageAdjust | One-count approximation on full-frame holdout, exact quantization not qualified |
| Optional contrast homogenization | New standalone guarded native helper; not integrated in released notebook | Default-off grayscale quadratic candidate and quantile scaling pass combined native ROI tests; guarded edge cases and full-field qualification pending |
| Background correction and enhancement | Existing notebook | Signed Real32 background and combined enhancement candidates pass native ROI comparisons; full sequence pending |
| Particle masks and centroids | Existing notebook; historical detection-count evidence | Independent mask and centroid parity pending |
| 2WCF-SVD coupling | Planned | Actual upstream solver, uint16 loader, paired dispatch, SVD and final-field visualization passed scoped Linux synthetic replays; experimental and native Windows gates pending |
| PIV and PTV trajectories | Future integration | Future integration |

The Python code is kept on a separate development branch, not merged into the released baseline. At this snapshot, 94 first-party unit tests pass on Windows Python 3.14, with five separate Linux vectorization tests; the original notebook remains unchanged.

### Measured numerical evidence

- Raw TIFF decoding and independently reimported lossless interchange: 100 frames of 1344 × 1024 pixels, 137,625,600 values, zero differences in each comparison.
- Full-field temporal projection comparison, 100 frames: 5,505,024 output values, zero violations of absolute normalized tolerance 5e-7. Maximum observed error 3.22e-8 (mean). This is tolerance-based, not bitwise Real32 equivalence.
- Default-scale morphology: held-out full frame, 1,376,256 pixels each for opening and top-hat, zero differences. Approximate ImageAdjust differed by one uint16 count in 287 pixels; exact gate remains open.
- Contrast quantile scaling: 16 cases (native equalized inputs, four quantiles), 27,648 output values, exact Real32 equality on these inputs. Standalone native wrapper passed eight guard/identity/formula checks. Subsequent independent grayscale global quadratic candidate: 7,865 held-out values within mixed 5e-7 tolerance; combined enhancement and optional contrast: 25,648 values within mixed 5e-6 tolerance. Deliberate rejection of nonpositive fitted fields is not universal native equivalence.
- The exact upstream Git tree was verified. All 11 upstream tests passed twice in restricted Linux synthetic execution. Independent 512 × 512 uint16 translation tests (three pairs) reproduced the shipped ridge-2 bias: median of per-pair median EPE 0.567568 px/pair versus 0.007991 for ridge 0.1 and 0.007089 with information-aware solver disabled, all with 100% matched interior retention. Numerical receipts repeated exactly. These are manufactured results, not experimental acceptance.
- Baseline qualification is limited to the specified test cases and software versions, not a guarantee of other acquisitions.

## Setup and usage

### Released Mathematica workflow

Use the [getting-started guide](../getting-started/index.md), [first-run tutorial](../tutorials/first-run.md) and [Wolfram examples](../reference/wolfram-examples.md). A licensed native Mathematica 12.1.1 Windows kernel was used for the numerical comparisons. Cloud license or cloud import availability is a separate matter. Use short local paths, keep raw data read-only, select the exact run prefix, and do not mix acquisitions. Obtain the private software and data separately under appropriate access permissions.

New standalone optional helper, available only on the development branch:

```wolfram
Get["ContrastHomogenization_v0.1.0.wl"];
corrected = OOCContrastHomogenize[image,
  "ContrastHomogenization" -> True,
  "ContrastHomogenizationQuantile" -> 0.99];
If[FailureQ[corrected], Print[corrected]; Abort[]];
```

The released v5.2 notebook is not yet wired to this helper. Default disabled returns the unchanged grayscale image. Invalid quantile or failed equalization is an explicit failure, not a silently substituted image.

### Python development source

The package scaffold is under `python/src/ooc_particle_flow` in the authorized private development checkout. The current standard-library reference modules can be tested without additional packages (development source import, not installation certification):

```powershell
cd python
$env:PYTHONPATH = 'src'
python -B -m unittest discover -s tests -v
```

A small synthetic example exercises the current reference API without real data:

```python
from array import array
from ooc_particle_flow.tiff_reference import Plane
from ooc_particle_flow.projections import temporal_projections
from ooc_particle_flow.tophat_reference import white_tophat_disk5
from ooc_particle_flow.contrast import contrast_homogenize

a = Plane(2, 2, array("H", [100, 200, 300, 400]))
b = Plane(2, 2, array("H", [200, 300, 400, 500]))
p = temporal_projections(iter([a, b]), sample=True)
assert p.count == 2
assert contrast_homogenize(a) is a
hat = white_tophat_disk5(a)
```

The original Python contrast interface accepts an explicitly supplied equalizer callback. A new experimental `enhance_candidate` combines the tested grayscale quadratic fit, square root, max filter and adjustment with optional contrast correction. It is not yet a full-field or production-qualified replacement; invalid fitted fields raise explicit errors.

### Planned uv setup (not yet a qualified installation recipe)

The intended portable distribution uses verified platform-specific uv, a pinned project-local Python 3.13 interpreter, locked binary dependencies and an explicit setup consent/readiness test. No global installation or administrator privileges should be necessary. A 26-wheel declared Windows closure was acquired and statically audited, but embedded native-component advisories, runtime admission and the lock remain outstanding. A separate existing Linux analysis runtime was used for first-party manufactured numerical and visualization controls, not native release qualification. The existing workstation environment is not adopted automatically.

After the lock and setup have passed qualification, the expected developer workflow is:

```powershell
# FUTURE workflow, only when the release supplies a qualified uv.lock
cd python
uv sync --locked
uv run --locked python -m unittest discover -s tests -v
```

Do not run an unlocked dependency installation as a workaround. User-facing setup will verify the packaged interpreter, lock, environment, smoke tests and failure diagnostics before marking readiness.

## Contrast homogenization

The optional method is derived from the UDV optical-processing workflow. Let the input frame be $I$, native brightness equalization be $B$, and the selected image quantile be $Q_p$.

\[
J=B(I),\qquad H=\frac{J}{Q_p(J)},\quad 0<p\le1.
\label{eq:contrast}
\]

The default quantile is 0.99 and the feature defaults off. Native real-valued corrected pixels can exceed one; do not silently clip before the explicitly selected export or downstream conversion. An all-black frame can fail brightness equalization, so record a guarded failure rather than divide by zero. The grayscale stage should be located consistently after existing enhancement/luminance conversion and before final export/segmentation, with insertion-point qualification against the baseline. Compare disabled and enabled on identical frames and independent known-displacement truth; report intensity distribution, saturated fraction at export, CNR, masks, centroids, common-support EPE and retention. Different preprocessing may benefit PTV but harm OFV.

## OFV coupling and first deliverables

The external solver consumes a dedicated directory of ordinary single-page uint16 TIFFs named `Frame_00000000.tiff`, etc.; the first number is the temporal index. Original camera filenames may sort incorrectly in the upstream loader. Preserve an adjacent manifest containing acquisition indices, original/output digests, crop origin and geometry, timestamps and calibration (unknown values remain unknown). No data should be uploaded to a remote service.

The shipped modular solver settings are a comparison profile, not a verified optimized default. Its [documented limitations](https://github.com/pienins/Optical-flow-svd-and-fourier-filtering/blob/adb408042bb48e24332af18d7a2670d31fcc5433/docs/status_and_limitations.md) show that information ridge fraction 2 can underestimate uniform displacement by about 20% while retaining all vectors. Compare the shipped profile, ridge 0.1, and information solver disabled; recover the historical FST-PSO training/validation provenance before labeling a profile optimized. Future FST-PSO tuning uses frozen objective and budget, separate train/validation/holdout cases and reproducible seeds. Consistency is not accuracy.

The first successful velocity-field pilot must provide:

1. A numbered image sequence with vector overlays on the original or explicitly registered processed image.
2. A numbered streamline image sequence colored by speed, with a consistent color scale, units, seed policy, masks and valid support.
3. A streamline video made from that sequence with fixed color scale, frame mapping and explicit display FPS (distinct from acquisition time).

Retain numerical vector arrays, accepted/rejected support, metadata and source image correspondence. Use pixels per frame pair until physical spatial and temporal calibration are known. With pixel spacing $s$ and frame-pair interval $\Delta t$:

\[
\mathbf v=\frac{s}{\Delta t}\,\mathbf d.
\label{eq:calibration}
\]

For anisotropic calibration use the corresponding axis scales and coordinate transformation. Videos and images are derived research data; keep restricted outputs private unless separately authorized.

## December 9 development update

The approved B5 program adds explicit nonoverlapping paired acquisition, field statistics and an independent flow-rate-normalized rectangular-duct reference. A 100-frame manufactured dispatch test calls exactly 50 pairs using one plane-wide normalization range. A separate OpenCV control (not 2WCF, not experimental data) generated three accepted-mask vector overlays, speed-colored streamlines, numerical fields and a three-frame readback-verified video. A NumPy/SciPy candidate matched independent synthetic projection and morphology references; timing is not a native workstation benchmark. The subsequent WCF qualification ran the actual upstream solver on 100 manufactured images with exactly 50 dispatched pairs, 100% interior retention and median EPE 0.007478 px/pair. Streaming moments matched independent batch statistics. Actual final-field vector and streamline PNGs and a three-frame decoded video were produced in disposable scratch storage; receipt hashes repeated exactly. SVD with no removed modes was identical to no SVD, while removing mode 0 degraded this test. A dependency-free Windows reference venv passed all 94 first-party tests; the shared numerical Windows environment, experimental fields and experimental visualization remain open. No new experimental images are published.

The straight-channel validation campaign requires independently verified geometry, physical pixel size, exposure separation within each pair, depth registration, valid-vector statistics and held-out reference comparisons before tuning. No new collaborator data or derived imagery are published here.

## Near-term gates (Python first)

| Gate | Next deliverable |
| --- | --- |
| P0 | Qualified locked uv environment, source provenance and install tests |
| P1 | Vectorized projections, upstream test/loader execution, known-displacement OFV benchmarks, first real pilot with three visualization outputs |
| P2 | Native-referenced background correction, enhancement, optional contrast homogenization, polarity and histogram matching; optimized implementations |
| P3 | Native-equivalent particle segmentation and small component filtering |
| P4 | Centroid coordinates and matching; calibration and error statistics |
| P5 | Full-sequence reference regression, independent acquisitions, end-to-end Python workflow |
| P6 | Measured performance, bounded streaming, packaging and first qualified release |

No parent gate is closed merely because a reference subgate passes. Compare common-grid EPE, retained fraction, bias, temporal artifacts, error distributions, runtime and memory. Preserve failed controls.

## Long-term research program

| Gate | Direction and acceptance condition |
| --- | --- |
| LT1–3 | CPU/memory/parallel optimization against identical reference outputs |
| LT4–6 | PIV, OFV and PTV integration; Mathematica-to-2WCF coupling through the same interchange/manifest and output contract, without requiring the notebook to duplicate the solver |
| LT7–9 | GPU evaluation, adaptive parameters, uncertainty; frozen independent benchmarks before promotion |
| LT10 | Independent OOC acquisition validation and comparison across modalities |
| LT11 | Portable releases, tutorials, maintained provenance |
| LT12 | Automated channel and obstacle segmentation, static/dynamic masks, wall geometry and expert annotations; test grayscale and segmented particle-image variants under identical support |
| LT13 | 2D boundary-conditioned, lift-enabled divergence-free interpolation (DFI), latest qualified solver and boundary setup; validate known flows, near-wall error, conservation and wall conditions |
| LT14 | Register depth planes, reconstruct channel surfaces from 2D scans using calibrated geometry, uncertainty and suitable variational stitching or other surface methods; compare independent geometry references |
| LT15 | Assemble 3D flow measurements from registered 2D OFV planes; identify temporal acquisition mismatch and out-of-plane observability before reconstruction |
| LT16 | 3D boundary-conditioned lift-enabled DFI with appropriate no-slip conditions on confirmed stationary solid surfaces, inlet/outlet boundary data, and validated reconstruction of missing components |
| LT17 | Statistical, Lagrangian and modal analysis; velocity super-resolution/sparse reconstruction; vorticity, Q-criterion, shear and pressure when derivatives, geometry, material and boundary assumptions are qualified |

A channel mask must not create artificial wall gradients that dominate optical flow. Keep the image, mask and evaluation support distinct: compare masked grayscale and masked binary/segmented images, test near-wall erosion or solver-aware validity, and use matched pair support. Record mask confidence, original coordinate mapping and wall normal orientation. No-slip is a physical assumption to verify for each stationary wall, not a blanket rule for moving or permeable boundaries.

Depth scans are not automatically simultaneous or three-component measurements. Two in-plane components in each slice do not directly measure the out-of-plane component. Reconstruct only under a declared observability model with continuity, boundary/inlet/outlet constraints, uncertainty and independent truth where available. For incompressible flow the constraint is

\[
\nabla\cdot\mathbf v=0,
\label{eq:continuity}
\]

with stationary impermeable no-slip walls satisfying

\[
\mathbf v|_{\Gamma_{\mathrm{wall}}}=\mathbf 0.
\label{eq:noslip}
\]

Treat 2D and 3D DFI as distinct scientific qualification gates. No 3D DFI implementation or completed reconstructed surface/field is claimed here.

## Rights and evidence

This is a documentation snapshot, not an experimental data release. ISSP retains experimental ownership and credit; software and documentation are by Mihails Birjukovs (INM). Only the previously approved reduced-resolution historical example is publicly displayed. All new graphics on this page are original conceptual diagrams. See [credits](../credits/index.md), [licensing](../licensing/index.md) and [validation](../validation/index.md).
