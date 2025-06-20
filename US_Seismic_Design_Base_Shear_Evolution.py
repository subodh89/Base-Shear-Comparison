"""
Seismic Base Shear Comparison Script
Comparing UBC 1961, UBC 1976, UBC 1988, and ASCE 7-05 methodologies

This script demonstrates the evolution of seismic design base shear calculations
from simple empirical methods to sophisticated probabilistic approaches.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from dataclasses import dataclass
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

@dataclass
class BuildingParameters:
    """Building characteristics for seismic analysis"""
    weight: float  # Building weight in kips
    height: float  # Building height in feet
    period: float  # Fundamental period in seconds
    importance: str  # Building importance category
    structural_system: str  # Type of lateral force resisting system
    soil_type: str  # Soil classification
    seismic_zone: int  # Seismic zone (for UBC codes)
    location: str  # Geographic location
    ss: float = 1.5  # ASCE 7 mapped spectral acceleration (short period)
    s1: float = 0.6  # ASCE 7 mapped spectral acceleration (1-sec period)

class SeismicCalculator:
    """Base class for seismic calculations"""
    
    def __init__(self, building: BuildingParameters):
        self.building = building
        
    def calculate_base_shear(self) -> Dict:
        """Calculate base shear - to be implemented by subclasses"""
        raise NotImplementedError

class UBC1961Calculator(SeismicCalculator):
    """UBC 1961 seismic base shear calculation"""
    
    def __init__(self, building: BuildingParameters):
        super().__init__(building)
        # UBC 1961 seismic coefficients by zone
        self.zone_coefficients = {
            0: 0.0,
            1: 0.025,
            2: 0.05,
            3: 0.10,
            4: 0.10
        }
        
    def get_seismic_coefficient(self) -> float:
        """Get basic seismic coefficient C"""
        return self.zone_coefficients.get(self.building.seismic_zone, 0.10)
    
    def calculate_base_shear(self) -> Dict:
        """Calculate base shear using V = CW formula"""
        C = self.get_seismic_coefficient()
        V = C * self.building.weight
        
        return {
            'base_shear': V,
            'coefficient': C,
            'formula': 'V = C × W',
            'details': {
                'C': C,
                'W': self.building.weight,
                'zone': self.building.seismic_zone
            }
        }

class UBC1976Calculator(SeismicCalculator):
    """UBC 1976 seismic base shear calculation"""
    
    def __init__(self, building: BuildingParameters):
        super().__init__(building)
        # Zone factors
        self.z_factors = {0: 0.0, 1: 0.075, 2: 0.15, 3: 0.30, 4: 0.40}
        # Importance factors
        self.i_factors = {'standard': 1.0, 'essential': 1.25, 'hazardous': 1.25}
        # K factors by structural system
        self.k_factors = {
            'moment_frame': 1.0,
            'braced_frame': 0.8,
            'shear_wall': 0.67,
            'dual_system': 0.8
        }
        # Site coefficients
        self.s_factors = {'rock': 1.0, 'stiff': 1.2, 'soft': 1.5}
        
    def get_factors(self) -> Tuple[float, float, float, float, float]:
        """Get Z, I, K, C, S factors"""
        Z = self.z_factors.get(self.building.seismic_zone, 0.40)
        I = self.i_factors.get(self.building.importance, 1.0)
        K = self.k_factors.get(self.building.structural_system, 1.0)
        
        # C factor: C = 1/(15*sqrt(T)) but not less than 0.12
        T = self.building.period
        C = max(1.0 / (15.0 * np.sqrt(T)), 0.12)
        
        S = self.s_factors.get(self.building.soil_type, 1.2)
        
        return Z, I, K, C, S
    
    def calculate_base_shear(self) -> Dict:
        """Calculate base shear using V = ZIKCSW formula"""
        Z, I, K, C, S = self.get_factors()
        V = Z * I * K * C * S * self.building.weight
        
        return {
            'base_shear': V,
            'coefficient': Z * I * K * C * S,
            'formula': 'V = Z × I × K × C × S × W',
            'details': {
                'Z': Z,
                'I': I,
                'K': K,
                'C': C,
                'S': S,
                'W': self.building.weight,
                'T': self.building.period
            }
        }

class UBC1988Calculator(SeismicCalculator):
    """UBC 1988 seismic base shear calculation (with improved soil factors)"""
    
    def __init__(self, building: BuildingParameters):
        super().__init__(building)
        # Zone factors (same as 1976)
        self.z_factors = {0: 0.0, 1: 0.075, 2: 0.15, 3: 0.30, 4: 0.40}
        # Importance factors
        self.i_factors = {'standard': 1.0, 'essential': 1.25, 'hazardous': 1.25}
        # Response modification factors (Rw - introduced concept)
        self.rw_factors = {
            'moment_frame': 12.0,
            'braced_frame': 8.0,
            'shear_wall': 8.0,
            'dual_system': 12.0
        }
        # Improved soil profile types S1-S4
        self.s_factors = {
            'S1': 1.0,  # Rock
            'S2': 1.2,  # Stiff soil
            'S3': 1.5,  # Soft soil  
            'S4': 2.0   # Very soft soil
        }
        
    def get_factors(self) -> Tuple[float, float, float, float, float]:
        """Get Z, I, Rw, C, S factors"""
        Z = self.z_factors.get(self.building.seismic_zone, 0.40)
        I = self.i_factors.get(self.building.importance, 1.0)
        Rw = self.rw_factors.get(self.building.structural_system, 8.0)
        
        # C factor with period dependency
        T = self.building.period
        S = self.s_factors.get(self.building.soil_type, 1.2)
        C = max(1.25 * S / (T**(2/3)), 0.075)  # Simplified form
    
        
        return Z, I, Rw, C, S
    
    def calculate_base_shear(self) -> Dict:
        """Calculate base shear using V = ZICSW/Rw formula"""
        Z, I, Rw, C, S = self.get_factors()
        V = (Z * I * C * S * self.building.weight) / Rw
        
        return {
            'base_shear': V,
            'coefficient': (Z * I * C * S) / Rw,
            'formula': 'V = (Z × I × C × S × W) / Rw',
            'details': {
                'Z': Z,
                'I': I,
                'Rw': Rw,
                'C': C,
                'S': S,
                'W': self.building.weight,
                'T': self.building.period
            }
        }

class ASCE705Calculator(SeismicCalculator):
    """ASCE 7-05 seismic base shear calculation"""
    
    def __init__(self, building: BuildingParameters):
        super().__init__(building)
        # Response modification factors
        self.r_factors = {
            'moment_frame': 8.0,
            'braced_frame': 6.0,
            'shear_wall': 5.0,
            'dual_system': 7.0
        }
        # Importance factors
        self.ie_factors = {'standard': 1.0, 'essential': 1.5, 'hazardous': 1.5}
        # Site factors based on site class and mapped accelerations
        self.site_factors = {
            'A': {'Fa': 0.8, 'Fv': 0.8},   # Hard rock
            'B': {'Fa': 1.0, 'Fv': 1.0},   # Rock
            'C': {'Fa': 1.2, 'Fv': 1.5},   # Very dense soil
            'D': {'Fa': 1.6, 'Fv': 2.0},   # Stiff soil
            'E': {'Fa': 2.5, 'Fv': 3.2}    # Soft soil
        }
        
    def get_site_factors(self) -> Tuple[float, float]:
        """Get site amplification factors Fa and Fv"""
        site_class = self.building.soil_type
        factors = self.site_factors.get(site_class, {'Fa': 1.2, 'Fv': 1.5})
        
        # Simplified - in practice these vary with input ground motion
        Fa = factors['Fa']
        Fv = factors['Fv']
        
        return Fa, Fv
    
    def calculate_design_spectra(self) -> Tuple[float, float]:
        """Calculate design spectral accelerations"""
        Fa, Fv = self.get_site_factors()
        
        # Site-modified spectral accelerations
        SMS = Fa * self.building.ss
        SM1 = Fv * self.building.s1
        
        # Design spectral accelerations
        SDS = (2.0/3.0) * SMS
        SD1 = (2.0/3.0) * SM1
        
        return SDS, SD1
    
    def calculate_base_shear(self) -> Dict:
        """Calculate base shear using V = Cs × W"""
        SDS, SD1 = self.calculate_design_spectra()
        R = self.r_factors.get(self.building.structural_system, 6.0)
        Ie = self.ie_factors.get(self.building.importance, 1.0)
        T = self.building.period
        
        # Calculate seismic response coefficient Cs
        Cs = SDS / (R / Ie)
        
        # Apply upper limit
        if T > 0:
            Cs_max = SD1 / (T * (R / Ie))
            Cs = min(Cs, Cs_max)
        
        # Apply lower limits
        Cs_min1 = 0.044 * SDS * Ie
        Cs_min2 = 0.5 * self.building.s1 / (R / Ie) if self.building.s1 >= 0.6 else 0
        Cs = max(Cs, Cs_min1, Cs_min2)
        
        V = Cs * self.building.weight
        
        return {
            'base_shear': V,
            'coefficient': Cs,
            'formula': 'V = Cs × W',
            'details': {
                'Cs': Cs,
                'SDS': SDS,
                'SD1': SD1,
                'R': R,
                'Ie': Ie,
                'T': T,
                'W': self.building.weight,
                'SMS': SDS * 1.5,  # Back-calculate for display
                'SM1': SD1 * 1.5
            }
        }

def compare_codes(building: BuildingParameters) -> pd.DataFrame:
    """Compare base shear calculations across all four codes"""
    
    calculators = {
        'UBC 1961': UBC1961Calculator(building),
        'UBC 1976': UBC1976Calculator(building),
        'UBC 1988': UBC1988Calculator(building),
        'ASCE 7-05': ASCE705Calculator(building)
    }
    
    results = []
    for code_name, calculator in calculators.items():
        result = calculator.calculate_base_shear()
        results.append({
            'Code': code_name,
            'Base Shear (kips)': round(result['base_shear'], 1),
            'Coefficient': round(result['coefficient'], 4),
            'Formula': result['formula'],
            'Complexity': len(result['details']) - 1  # Subtract weight
        })
    
    return pd.DataFrame(results)

def plot_comparison(results_df: pd.DataFrame, building: BuildingParameters):
    """Create visualization comparing the results"""
    
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
    
    # Base shear comparison
    bars1 = ax1.bar(results_df['Code'], results_df['Base Shear (kips)'], 
                   color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4'])
    ax1.set_title('Base Shear Comparison', fontsize=14, fontweight='bold')
    ax1.set_ylabel('Base Shear (kips)')
    ax1.tick_params(axis='x', rotation=45)
    
    # Add value labels on bars
    for bar in bars1:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                f'{height:.1f}', ha='center', va='bottom', fontweight='bold')
    
    # Coefficient comparison
    bars2 = ax2.bar(results_df['Code'], results_df['Coefficient'], 
                   color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4'])
    ax2.set_title('Seismic Coefficient Comparison', fontsize=14, fontweight='bold')
    ax2.set_ylabel('Seismic Coefficient')
    ax2.tick_params(axis='x', rotation=45)
    
    # Add value labels
    for bar in bars2:
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                f'{height:.4f}', ha='center', va='bottom', fontweight='bold')
    
    # Complexity evolution
    ax3.plot(results_df['Code'], results_df['Complexity'], 'o-', linewidth=3, 
             markersize=8, color='#E74C3C')
    ax3.set_title('Code Complexity Evolution', fontsize=14, fontweight='bold')
    ax3.set_ylabel('Number of Variables')
    ax3.tick_params(axis='x', rotation=45)
    ax3.grid(True, alpha=0.3)
    
    # Relative base shear (normalized to UBC 1961)
    base_1961 = results_df.iloc[0]['Base Shear (kips)']
    relative_shear = results_df['Base Shear (kips)'] / base_1961
    
    bars4 = ax4.bar(results_df['Code'], relative_shear, 
                   color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4'])
    ax4.set_title('Base Shear Relative to UBC 1961', fontsize=14, fontweight='bold')
    ax4.set_ylabel('Ratio')
    ax4.tick_params(axis='x', rotation=45)
    ax4.axhline(y=1.0, color='red', linestyle='--', alpha=0.7, label='UBC 1961 Reference')
    
    # Add value labels
    for bar in bars4:
        height = bar.get_height()
        ax4.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                f'{height:.2f}x', ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    plt.suptitle(f'Seismic Base Shear Evolution Analysis\n' +
                f'{building.structural_system.title()} Building - Zone {building.seismic_zone} - {building.soil_type} Soil',
                fontsize=16, fontweight='bold', y=0.98)
    plt.show()

def sensitivity_analysis(base_building: BuildingParameters) -> None:
    """Perform sensitivity analysis on key parameters"""
    
    # Period sensitivity
    periods = np.linspace(0.1, 2.0, 20)
    results_by_period = {code: [] for code in ['UBC 1961', 'UBC 1976', 'UBC 1988', 'ASCE 7-05']}
    
    for T in periods:
        test_building = BuildingParameters(
            weight=base_building.weight,
            height=base_building.height,
            period=T,
            importance=base_building.importance,
            structural_system=base_building.structural_system,
            soil_type=base_building.soil_type,
            seismic_zone=base_building.seismic_zone,
            location=base_building.location,
            ss=base_building.ss,
            s1=base_building.s1
        )
        
        calculators = {
            'UBC 1961': UBC1961Calculator(test_building),
            'UBC 1976': UBC1976Calculator(test_building),
            'UBC 1988': UBC1988Calculator(test_building),
            'ASCE 7-05': ASCE705Calculator(test_building)
        }
        
        for code_name, calculator in calculators.items():
            result = calculator.calculate_base_shear()
            results_by_period[code_name].append(result['base_shear'])
    
    # Plot sensitivity
    plt.figure(figsize=(12, 8))
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4']
    
    for i, (code, shears) in enumerate(results_by_period.items()):
        plt.plot(periods, shears, 'o-', linewidth=2, label=code, color=colors[i])
    
    plt.xlabel('Building Period (seconds)', fontsize=12)
    plt.ylabel('Base Shear (kips)', fontsize=12)
    plt.title('Period Sensitivity Analysis\nBase Shear vs. Building Period', fontsize=14, fontweight='bold')
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3)
    plt.show()

def print_detailed_results(building: BuildingParameters, results_df: pd.DataFrame):
    """Print detailed calculation results"""
    
    print("="*80)
    print(f"SEISMIC BASE SHEAR COMPARISON ANALYSIS")
    print("="*80)
    print(f"Building Characteristics:")
    print(f"  • Weight: {building.weight:,} kips")
    print(f"  • Height: {building.height} ft")
    print(f"  • Period: {building.period} seconds")
    print(f"  • System: {building.structural_system.replace('_', ' ').title()}")
    print(f"  • Importance: {building.importance.title()}")
    print(f"  • Soil Type: {building.soil_type}")
    print(f"  • Seismic Zone: {building.seismic_zone}")
    print(f"  • Location: {building.location}")
    
    if hasattr(building, 'ss') and hasattr(building, 's1'):
        print(f"  • Mapped SS: {building.ss}g")
        print(f"  • Mapped S1: {building.s1}g")
    
    print("\n" + "="*80)
    print("CALCULATION RESULTS")
    print("="*80)
    
    # Display results table
    print(results_df.to_string(index=False))
    
    print(f"\nKEY OBSERVATIONS:")
    print(f"• Code complexity increased {results_df.iloc[-1]['Complexity']/results_df.iloc[0]['Complexity']:.1f}x from 1961 to 2005")
    
    base_1961 = results_df.iloc[0]['Base Shear (kips)']
    base_2005 = results_df.iloc[-1]['Base Shear (kips)']
    ratio = base_2005 / base_1961
    
    if ratio > 1.1:
        print(f"• ASCE 7-05 produces {ratio:.1f}x higher base shear than UBC 1961")
    elif ratio < 0.9:
        print(f"• ASCE 7-05 produces {1/ratio:.1f}x lower base shear than UBC 1961")
    else:
        print(f"• ASCE 7-05 and UBC 1961 produce similar base shear values")
    
    max_shear = results_df['Base Shear (kips)'].max()
    min_shear = results_df['Base Shear (kips)'].min()
    print(f"• Range of base shear values: {min_shear:.1f} to {max_shear:.1f} kips ({max_shear/min_shear:.1f}x variation)")

def main():
    """Main execution function"""
    
    # Define example buildings for comparison
    example_buildings = [
        BuildingParameters(
            weight=5000,
            height=120,
            period=1.2,
            importance='standard',
            structural_system='moment_frame',
            soil_type='C',  # ASCE 7 notation
            seismic_zone=4,
            location='Los Angeles, CA',
            ss=1.5,
            s1=0.6
        ),
        BuildingParameters(
            weight=8000,
            height=80,
            period=0.8,
            importance='essential',
            structural_system='shear_wall',
            soil_type='D',
            seismic_zone=3,
            location='San Francisco, CA',
            ss=1.8,
            s1=0.8
        ),
        BuildingParameters(
            weight=3000,
            height=60,
            period=0.6,
            importance='standard',
            structural_system='braced_frame',
            soil_type='B',
            seismic_zone=2,
            location='Seattle, WA',
            ss=1.0,
            s1=0.4
        )
    ]
    
    # Analyze each building
    for i, building in enumerate(example_buildings, 1):
        print(f"\n{'='*20} BUILDING {i} ANALYSIS {'='*20}")
        
        # Calculate comparisons
        results_df = compare_codes(building)
        
        # Print detailed results
        print_detailed_results(building, results_df)
        
        # Create plots
        plot_comparison(results_df, building)
        
        # Sensitivity analysis for first building only
        if i == 1:
            print(f"\nPERFORMING SENSITIVITY ANALYSIS...")
            sensitivity_analysis(building)
    
    print(f"\n{'='*80}")
    print("ANALYSIS COMPLETE")
    print("="*80)
    print("This comparison demonstrates the evolution of seismic design from")
    print("simple empirical methods to sophisticated probabilistic approaches,")
    print("reflecting 44 years of earthquake engineering advancement.")
    print("="*80)

if __name__ == "__main__":
    main()