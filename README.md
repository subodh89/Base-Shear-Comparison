# US Seismic Design Base Shear Evolution

A Python tool for comparing seismic base shear calculations across four major US building codes: UBC 1961, UBC 1976, UBC 1988, and ASCE 7-05. This script demonstrates the evolution of seismic design methodologies from simple empirical approaches to sophisticated probabilistic methods.

## Overview

This project provides structural engineers and researchers with a tool to understand how seismic design requirements have evolved over 44 years of earthquake engineering advancement. It calculates and compares base shear values using the formulas from each code era, highlighting the increasing complexity and refinement of seismic hazard assessment.

## Features

- **Multi-code comparison**: Calculate base shear using four different building codes
- **Detailed breakdowns**: View individual factors and intermediate calculations
- **Visualization**: Generate comparison charts and sensitivity analysis plots
- **Sensitivity analysis**: Analyze how building period affects base shear across codes
- **Multiple building types**: Support for various structural systems and soil conditions

## Code Evolution Summary

| Code | Year | Formula | Key Innovation |
|------|------|---------|----------------|
| UBC 1961 | 1961 | V = C × W | Simple zone-based coefficient |
| UBC 1976 | 1976 | V = Z × I × K × C × S × W | Introduced importance, structural system, and soil factors |
| UBC 1988 | 1988 | V = (Z × I × C × S × W) / Rw | Response modification factor (Rw) for ductility |
| ASCE 7-05 | 2005 | V = Cs × W | Site-specific spectral accelerations, probabilistic approach |

## Installation

### Dependencies

```bash
pip install numpy pandas matplotlib
```

### Requirements

- Python 3.7+
- NumPy
- Pandas
- Matplotlib

## Usage

### Basic Usage

Run the script to analyze three example buildings:

```bash
python US_Seismic_Design_Base_Shear_Evolution.py
```

### Custom Building Analysis

```python
from US_Seismic_Design_Base_Shear_Evolution import (
    BuildingParameters,
    compare_codes,
    print_detailed_results,
    plot_comparison
)

# Define your building
building = BuildingParameters(
    weight=5000,           # Building weight in kips
    height=120,            # Building height in feet
    period=1.2,            # Fundamental period in seconds
    importance='standard', # 'standard', 'essential', or 'hazardous'
    structural_system='moment_frame',  # See options below
    soil_type='C',         # Site class (A-E for ASCE 7)
    seismic_zone=4,        # Seismic zone (0-4 for UBC)
    location='Los Angeles, CA',
    ss=1.5,                # Mapped spectral acceleration (short period)
    s1=0.6                 # Mapped spectral acceleration (1-sec)
)

# Calculate and compare
results = compare_codes(building)
print_detailed_results(building, results)
plot_comparison(results, building)
```

## Building Parameters

### Structural Systems

| System | Description | Typical Buildings |
|--------|-------------|-------------------|
| `moment_frame` | Special moment-resisting frame | High-rise buildings |
| `braced_frame` | Concentrically braced frame | Mid-rise commercial |
| `shear_wall` | Shear wall system | Residential, parking |
| `dual_system` | Combined frame and walls | Large commercial |

### Importance Categories

| Category | Description | Examples |
|----------|-------------|----------|
| `standard` | Normal occupancy | Offices, residential |
| `essential` | Critical facilities | Hospitals, fire stations |
| `hazardous` | Hazardous materials | Chemical plants |

### Soil Types

For ASCE 7-05 (Site Class):
- **A**: Hard rock (Vs > 5000 ft/s)
- **B**: Rock (2500 < Vs < 5000 ft/s)
- **C**: Very dense soil (1200 < Vs < 2500 ft/s)
- **D**: Stiff soil (600 < Vs < 1200 ft/s)
- **E**: Soft soil (Vs < 600 ft/s)

For UBC codes:
- **rock** / **S1**: Rock conditions
- **stiff** / **S2**: Stiff soil
- **soft** / **S3**: Soft soil
- **S4**: Very soft soil (UBC 1988)

### Seismic Zones (UBC)

| Zone | Description | Examples |
|------|-------------|----------|
| 0 | No damage expected | Eastern US (historically) |
| 1 | Minor damage | Low seismicity areas |
| 2 | Moderate damage | Moderate seismicity |
| 3 | Major damage | High seismicity |
| 4 | Close to major faults | California, Alaska |

## Architecture

### Class Structure

```
SeismicCalculator (Base Class)
├── UBC1961Calculator
├── UBC1976Calculator
├── UBC1988Calculator
└── ASCE705Calculator
```

### Key Classes

#### `BuildingParameters`
Dataclass containing all building characteristics needed for seismic analysis.

#### `SeismicCalculator`
Abstract base class defining the interface for all code-specific calculators.

#### Calculator Classes
Each calculator implements the `calculate_base_shear()` method returning:
- `base_shear`: Calculated base shear in kips
- `coefficient`: Effective seismic coefficient
- `formula`: Human-readable formula string
- `details`: Dictionary of all intermediate values

### Key Functions

- `compare_codes(building)`: Returns DataFrame comparing all four codes
- `plot_comparison(results_df, building)`: Creates 4-panel visualization
- `sensitivity_analysis(building)`: Period sensitivity analysis with plots
- `print_detailed_results(building, results_df)`: Detailed console output

## Output

### Console Output

```
================================================================================
SEISMIC BASE SHEAR COMPARISON ANALYSIS
================================================================================
Building Characteristics:
  • Weight: 5,000 kips
  • Height: 120 ft
  • Period: 1.2 seconds
  • System: Moment Frame
  ...

================================================================================
CALCULATION RESULTS
================================================================================
      Code  Base Shear (kips)  Coefficient                    Formula  Complexity
  UBC 1961              500.0       0.1000                    V = C × W           2
  UBC 1976              648.1       0.1296    V = Z × I × K × C × S × W           6
  UBC 1988              278.5       0.0557  V = (Z × I × C × S × W) / Rw           6
 ASCE 7-05              520.8       0.1042                   V = Cs × W           8
```

### Visualizations

The script generates:
1. **Base Shear Comparison**: Bar chart of absolute values
2. **Coefficient Comparison**: Bar chart of seismic coefficients
3. **Complexity Evolution**: Line plot showing increasing variables
4. **Relative Comparison**: Normalized to UBC 1961 baseline
5. **Period Sensitivity**: Base shear vs. period for all codes

## Technical Details

### Formula Breakdown

#### UBC 1961
```
V = C × W
```
- C = Zone-based coefficient (0.025 to 0.10)

#### UBC 1976
```
V = Z × I × K × C × S × W
```
- Z = Zone factor
- I = Importance factor
- K = Structural system factor
- C = 1/(15√T) ≥ 0.12
- S = Soil factor

#### UBC 1988
```
V = (Z × I × C × S × W) / Rw
```
- Rw = Response modification factor (accounts for ductility)
- C = 1.25S/T^(2/3)

#### ASCE 7-05
```
V = Cs × W

Cs = SDS/(R/Ie)

Limited by:
- Upper: SD1/(T × R/Ie)
- Lower: 0.044 × SDS × Ie
```
- SDS, SD1 = Design spectral accelerations
- R = Response modification factor
- Ie = Importance factor

## Key Observations

1. **Complexity Growth**: Code complexity increased significantly, from 2 variables (1961) to 8+ variables (2005)

2. **Probabilistic Shift**: ASCE 7-05 uses site-specific probabilistic ground motion rather than deterministic zones

3. **Ductility Recognition**: UBC 1988 introduced response modification factors (Rw) to account for structural ductility

4. **Period Sensitivity**: Modern codes show stronger period-dependence reflecting improved understanding of dynamic response

5. **Soil Effects**: Progressive refinement of soil amplification factors from simple multipliers to site-specific coefficients

## Example Results

For a typical 5000-kip moment frame building in Zone 4:

| Code | Base Shear | Relative to 1961 |
|------|------------|------------------|
| UBC 1961 | 500 kips | 1.00x |
| UBC 1976 | 648 kips | 1.30x |
| UBC 1988 | 279 kips | 0.56x |
| ASCE 7-05 | 521 kips | 1.04x |

## Limitations

- Simplified site factors (actual ASCE 7 values depend on specific Ss and S1)
- Does not include all code-specific limits and exceptions
- UBC soil types mapped to ASCE 7 site classes for comparison
- Educational purposes only - not for actual design

## References

- UBC (1961). Uniform Building Code. International Conference of Building Officials.
- UBC (1976). Uniform Building Code. International Conference of Building Officials.
- UBC (1988). Uniform Building Code. International Conference of Building Officials.
- ASCE (2005). ASCE 7-05: Minimum Design Loads for Buildings and Other Structures.

## License

This project is intended for educational and research purposes.

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests for:
- Additional building codes (e.g., ASCE 7-10, ASCE 7-16, ASCE 7-22)
- International codes comparison
- Additional visualization options
- Bug fixes and improvements
