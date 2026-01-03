Ehrhardt_2024_Data (RosDok) — CSV conversions

Source:
- Erhardt_2024_Data.zip (RosDok DOI: 10.18453/rosdok_id00004569)
- Converted from TXT to CSV with explicit headers.

HOM dip curves (coincidence rate vs delay):
- FIG_3B.csv, FIG_3E.csv, FIG_3F.csv
Columns:
- tau_ps: time delay τ in picoseconds
- coincidence_hz: coincidence rate C in Hz (acquisition time T=10 s per point per documentation)
- source_file: original TXT filename
- config: panel identifier (FIG_3B / FIG_3E / FIG_3F)

Propagation-distance scans:
- FIG_3C.csv
Columns:
- z_mm: propagation distance z in mm
- C_ind_hz, C_ind_err_hz: indistinguishable coincidences and statistical error (T=1000 s)
- C_dis_hz, C_dis_err_hz: distinguishable coincidences and statistical error (T=2000 s)
- source_file

- FIG_3D.csv
Columns:
- z_mm: propagation distance z in mm
- visibility_v: HOM visibility computed as v = C_ind/C_dis - 1
- visibility_err: v_err = v * (|C_ind_err/C_ind| + |C_dis_err/C_dis|)
- source_file

Notes:
- The original TXT files have no header row; the column meanings are taken from the dataset documentation PDF.
- The three HOM curves correspond to panels (B, E, F) of Fig. 3 in the associated Science 2024 paper; mapping to specific device/condition is handled in the manuscript/analysis layer.
