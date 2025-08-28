# Trustworthy AI Coverage Analyzer

A comprehensive Python tool for analyzing framework coverage of trustworthy AI threats, generating heat maps, gap analysis charts, and coverage tier classifications.

## Overview

This tool processes HTML tables containing trustworthy AI framework coverage data and generates publication-quality visualizations including:

- **Heat Map**: Framework coverage visualization with gradient red coloring
- **Gap Analysis Charts**: Four different perspectives on coverage gaps
- **Summary Table**: Top 5 lowest-covered threats
- **Gap Tier Classification**: Scientifically-based threat categorization

## Features

### 1. Framework Coverage Heat Map
- Converts emoji symbols (🟩🟦🟨⬜) to numerical gap levels (0-3)
- Generates gradient red heat map where darker = less coverage
- Includes "Gap Level" colorbar with numerical annotations
- Outputs: `framework_coverage_heatmap.png/pdf`

### 2. Gap Analysis Charts (4 variants)
- **Chart 1**: Original threat order (steelblue bars)
- **Chart 2**: Sorted by highest gaps first (steelblue bars)  
- **Chart 3**: Top 5 critical threats only (red bars, thinner width)
- **Chart 4**: Scientific gap tier classification (color-coded by tier)
- All charts use "Coverage Gap Score" terminology

### 3. Gap Tier Classification (Chart 4)
Scientifically-based tiers using 6-framework scoring system:
- **High Gap (11+)**: Red bars - Critical gaps requiring urgent attention
- **Moderate Gap (7-10)**: Blue bars - Inconsistent coverage needing improvement  
- **Low Gap (0-6)**: Green bars - Well-covered threats showing best practices

### 4. Summary Analytics
- Console output with framework rankings and threat statistics
- Top 5 lowest-covered threats table
- Coverage distribution percentages
- Gap analysis insights

## Requirements

### System Dependencies
- Python 3.8+
- uv package manager (recommended) or pip

### Python Dependencies
- beautifulsoup4
- pandas  
- matplotlib
- seaborn
- numpy

## Project Structure

The project includes:
- `trustworthy_ai_coverage_analyzer.py` - Main analysis script  
- `pyproject.toml` - Project dependencies and configuration
- `Framework Coverage.html` - Input data file (user-provided)
- `output/` - Generated visualizations directory

## Setup Guide

### Option 1: Using uv (Recommended)

1. **Install uv** (if not already installed):
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. **Navigate to project directory**:
   ```bash
   cd "/path/to/your/project/NICT_Internship"
   ```

3. **Sync dependencies** (reads from pyproject.toml and creates/updates virtual environment):
   ```bash
   uv sync
   ```

4. **Run the analyzer**:
   ```bash
   uv run python trustworthy_ai_coverage_analyzer.py
   ```

### Option 2: Using pip

1. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install beautifulsoup4 pandas matplotlib seaborn numpy
   ```

3. **Run the analyzer**:
   ```bash
   python trustworthy_ai_coverage_analyzer.py
   ```

## Usage

### Input Requirements

The tool expects an HTML file named `Framework Coverage.html` in the same directory with:
- Table structure containing threats (rows) and frameworks (columns)
- Coverage symbols: 🟩 (Fully Addressed), 🟦 (Mostly), 🟨 (Partially), ⬜ (Not Addressed)
- Proper HTML table format with headers

### Running the Analysis

```bash
# Using uv (recommended)
uv run python trustworthy_ai_coverage_analyzer.py

# Using standard Python
python trustworthy_ai_coverage_analyzer.py
```

### Output Structure

The tool automatically creates organized output directories:

```
output/
├── png/                                    # PNG images (300 DPI)
│   ├── framework_coverage_heatmap.png     # Main heat map
│   ├── chart1_original_order.png          # Threats in original order
│   ├── chart2_sorted_most_uncovered.png   # Sorted by gap score
│   ├── chart3_top5_threats.png            # Top 5 critical threats
│   ├── chart4_focused_ranking.png         # Gap tier classification
│   └── top5_threats_table.png             # Summary table
└── pdf/                                    # PDF versions (same files)
    ├── framework_coverage_heatmap.pdf
    ├── chart1_original_order.pdf
    ├── chart2_sorted_most_uncovered.pdf
    ├── chart3_top5_threats.pdf
    ├── chart4_focused_ranking.pdf
    └── top5_threats_table.pdf
```

## Technical Details

### Symbol Mapping
The tool converts coverage symbols to numerical gap scores:
- 🟩 (Fully Addressed) → 0 points
- 🟦 (Mostly Addressed) → 1 point  
- 🟨 (Partially Addressed) → 2 points
- ⬜ (Not Addressed) → 3 points

Higher scores indicate larger coverage gaps.

### Gap Tier Methodology
Based on mathematical framework analysis across 6 frameworks:
- **Total possible gap score**: 18 (6 frameworks × 3 points)
- **Total possible best score**: 0 (6 frameworks × 0 points)
- **Tier thresholds**:
  - High Gap (11+): Average ≥1.83 (approaching "Partially Addressed")
  - Moderate Gap (7-10): Average 1.17-1.67 (mixed coverage)
  - Low Gap (0-6): Average ≤1.0 (mostly "Mostly Addressed")

### Chart Specifications
- **Resolution**: 300 DPI for publication quality
- **Formats**: Both PNG and PDF generated automatically
- **Colors**: 
  - Heat map: Red gradient (Reds colormap)
  - Charts 1-2: Steelblue bars
  - Chart 3: Crimson bars (thinner width=0.6)
  - Chart 4: Color-coded by tier (red/blue/green)
- **Typography**: Professional fonts with proper sizing
- **Layout**: Rotated labels (45°) with tight layout optimization

## Console Output

The tool provides comprehensive analytics including:
- Framework rankings by average coverage score
- Overall coverage distribution percentages  
- Most and least comprehensively addressed threats
- Gap analysis summary with top 5 critical threats
- Statistical insights about coverage patterns

## Troubleshooting

### Common Issues

1. **ModuleNotFoundError**: Install missing dependencies using uv or pip
2. **File not found**: Ensure `Framework Coverage.html` exists in the same directory
3. **HTML parsing errors**: Verify HTML table structure and symbol consistency
4. **Permission errors**: Ensure write permissions in the current directory (output folders are created automatically)

### File Requirements
- Input file must be named exactly: `Framework Coverage.html`
- HTML table must have proper structure with `<table>`, `<tr>`, `<td>` tags
- Coverage symbols must be the exact Unicode characters: 🟩🟦🟨⬜

## Research Applications

This tool is designed for:
- **Academic Research**: Publication-quality visualizations for papers
- **Policy Analysis**: Framework comparison and gap identification
- **Standards Development**: Evidence-based improvement recommendations
- **Regulatory Assessment**: Systematic coverage evaluation

## License

This tool is developed for research purposes in trustworthy AI framework analysis.

## Author

Generated for trustworthy AI research analysis.

---

**Note**: This tool processes HTML tables with specific emoji symbols representing coverage levels. Ensure your input data follows the expected format for optimal results.# TrustworthyAI-FrameworkCoverage
