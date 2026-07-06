# PROJECT AEROVIEW — Open-Circuit Suction Wind Tunnel

Cosmos Club aerospace engineering project (2025–26). An open-circuit suction wind tunnel built to compare the aerodynamic performance of three NACA airfoil profiles: **NACA 0012**, **NACA 2412**, and **NACA 4412**.

## Overview

This project involved end-to-end design and fabrication of a wind tunnel test rig, including:

- **Flow conditioning**: honeycomb flow straightener, contraction and diffuser sections
- **Test articles**: 3D-printed NACA airfoil wings with angle-indexing wedges
- **Test stand**: streamlined support structure with wall-clearance and blockage-ratio considerations
- **Flow visualization**: smoke injector system
- **Fabrication**: wood panel cutting, epoxy/hot-glue assembly, PVC tape sealing

## Repository Structure

```
├── docs/                     # Final report and weekly activity reports
│   ├── PROJECT_AEROVIEW_*.docx   # Final consolidated report
│   ├── head-reports/          # Club president weekly reports
│   └── team-reports/          # Individual member final reports
├── models/
│   ├── stl/                   # 3D-printable airfoil & stand components
│   ├── cad/                   # FreeCAD source model
│   ├── dwg/                   # Panel cut templates (contraction/diffuser)
│   └── zoo/                   # Zoo Design Studio components (duct sections)
│       └── kcl-source/        # Parametric KCL source files
├── scripts/
│   └── AEROVIEW_WindTunnel.py # Python script for generating STL geometry
└── gallery/                   # Build photos and videos
```

## Models

| File | Description |
|---|---|
| `NACA_0012.stl` | Symmetric airfoil (baseline) |
| `NACA_2412.stl` | Cambered airfoil |
| `NACA_4412.stl` | Higher-camber airfoil |
| `stand_angle_wedges.stl` | Angle-of-attack indexing wedges |
| `stand_base_post.stl` | Test stand base/post |
| `wind_tunnel_honeycomb_v2.stl` | Honeycomb flow straightener |
| `AEROVIEW.FCStd` | FreeCAD source assembly |
| `Contraction_Panel_Fixed.dwg` / `Diffuser_Panel_Fixed.dwg` | Panel cut templates |

### Zoo Design Studio Components (Duct Sections)

Designed parametrically in [Zoo Design Studio](https://zoo.dev) and exported as STL for fabrication/reference. KCL source retained where available for future parametric edits.

| File | Description |
|---|---|
| `03_slit_nozzle.stl` | Slit nozzle section |
| `04_test_section_frame.stl` | Test section frame |
| `05_diffuser.stl` | Diffuser section |
| `06_fan_box.stl` | Fan housing/box |
| `07_wing_mount.stl` | Wing mount fixture |
| `kcl-source/01_contraction.kcl` | Contraction section (KCL source) |
| `kcl-source/06_fan_box.kcl` | Fan box (KCL source) |

> Note: the honeycomb flow straightener is represented by `models/stl/wind_tunnel_honeycomb_v2.stl` (a higher-resolution Zoo export of the same part was omitted to keep repo size reasonable).

## Team

Cosmos Club — 마준성, 김준원, 박지훈, 이민우, 김시우, 김시현, 박해윤, 정영훈, 최지완

## License

Educational project — content shared for portfolio/documentation purposes.
