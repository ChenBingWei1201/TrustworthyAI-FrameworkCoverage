#!/usr/bin/env python3
"""
Trustworthy AI Coverage Analyzer

This script provides comprehensive analysis of trustworthy AI framework coverage
across various threats, generating multiple visualization types:

- Framework coverage heat map with gradient red coloring
- Four gap analysis charts showing different perspectives
- Scientific gap tier classification (High/Moderate/Low)
- Summary table of lowest-covered threats
- Statistical coverage analysis

The tool converts HTML table coverage symbols (🟩🟦🟨⬜) to numerical gap scores
and produces publication-quality visualizations for research and policy analysis.

Requirements:
    beautifulsoup4, pandas, matplotlib, seaborn, numpy

Usage:
    uv run python trustworthy_ai_coverage_analyzer.py
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from bs4 import BeautifulSoup
import os

def parse_html_table(html_file_path):
    """
    Parse the HTML table and extract threat categories, frameworks, and coverage data.
    
    Args:
        html_file_path (str): Path to the HTML file
        
    Returns:
        tuple: (threats, frameworks, coverage_matrix)
    """
    with open(html_file_path, 'r', encoding='utf-8') as file:
        soup = BeautifulSoup(file.read(), 'html.parser')
    
    # Find the table
    table = soup.find('table', class_='waffle')
    if not table:
        raise ValueError("Could not find the data table in HTML file")
    
    # Get all rows
    all_rows = table.find_all('tr')
    
    # Find the header row with framework names (first row in tbody)
    header_row = None
    for row in all_rows:
        if row.find('td', class_='s0'):
            header_row = row
            break
    
    if not header_row:
        raise ValueError("Could not find header row with framework names")
    
    # Extract framework names from header row
    frameworks = []
    header_cells = header_row.find_all('td', class_='s0')
    
    for cell in header_cells:
        text = cell.get_text(strip=True)
        if text and text != 'Threat Category':
            frameworks.append(text)
    
    
    # Extract threat categories and coverage data
    threats = []
    coverage_data = []
    
    # Skip header rows and process data rows
    data_rows = [row for row in all_rows if row.find('td') and not row.find('td', class_='s0')]
    
    for row in data_rows:
        cells = row.find_all('td')
        if len(cells) < 2:
            continue
            
        # Get threat category (first non-freezebar cell)
        threat_cell = None
        for cell in cells:
            if not cell.get('class') or 'freezebar-cell' not in ' '.join(cell.get('class', [])):
                threat_cell = cell
                break
        
        if not threat_cell:
            continue
            
        threat_text = threat_cell.get_text(strip=True)
        
        # Skip empty rows or definition rows
        if not threat_text or 'Definitions of Coverage Level' in threat_text or threat_text == '':
            continue
            
        threats.append(threat_text)
        
        # Extract coverage symbols for each framework
        row_coverage = []
        # Find cells that contain coverage symbols (skip freezebar and empty cells)
        coverage_cells = []
        for cell in cells[1:]:  # Skip first cell (threat name)
            if (cell.get('class') and 'freezebar-cell' not in ' '.join(cell.get('class', [])) 
                and cell.get_text(strip=True) in ['🟩', '🟦', '🟨', '⬜']):
                coverage_cells.append(cell)
        
        # Take only the first len(frameworks) coverage cells
        for i in range(len(frameworks)):
            if i < len(coverage_cells):
                symbol = coverage_cells[i].get_text(strip=True)
                row_coverage.append(symbol)
            else:
                row_coverage.append('⬜')  # Default to not addressed
        
        coverage_data.append(row_coverage)
    
    return threats, frameworks, coverage_data

def convert_symbols_to_values(coverage_data):
    """
    Convert emoji symbols to numerical gap scores for comprehensive coverage analysis.
    
    Args:
        coverage_data (list): Matrix of emoji symbols
        
    Returns:
        numpy.ndarray: Numerical matrix for heat map
    """
    symbol_mapping = {
        '🟩': 0,  # Fully Addressed - lightest red
        '🟦': 1,  # Mostly Addressed
        '🟨': 2,  # Partially Addressed  
        '⬜': 3,  # Not Addressed - darkest red
        '': 3     # Empty cells treated as not addressed
    }
    
    numerical_data = []
    for row in coverage_data:
        numerical_row = []
        for symbol in row:
            value = symbol_mapping.get(symbol, 0)
            numerical_row.append(value)
        numerical_data.append(numerical_row)
    
    return np.array(numerical_data)

def create_heatmap(threats, frameworks, data_matrix, output_file='output/png/framework_coverage_heatmap.png'):
    """
    Create and save a gradient red heat map.
    
    Args:
        threats (list): List of threat categories
        frameworks (list): List of framework names
        data_matrix (numpy.ndarray): Numerical coverage data
        output_file (str): Output file name
    """
    # Ensure output directories exist
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    pdf_file = output_file.replace('output/png/', 'output/pdf/').replace('.png', '.pdf')
    os.makedirs(os.path.dirname(pdf_file), exist_ok=True)
    # Set up the plot style
    plt.style.use('default')
    sns.set_palette("Reds")
    
    # Create figure with appropriate size
    fig_width = max(10, len(frameworks) * 1.5)
    fig_height = max(8, len(threats) * 0.4)
    
    plt.figure(figsize=(fig_width, fig_height))
    
    # Create DataFrame for seaborn
    df = pd.DataFrame(data_matrix, 
                     index=threats, 
                     columns=frameworks)
    
    # Create the heatmap with gradient red colors
    ax = sns.heatmap(df, 
                     annot=False,  # No annotations for clean look
                     cmap='Reds',  # Red gradient colormap
                     cbar_kws={'label': 'Gap Level'},
                     linewidths=0.5,
                     linecolor='white',
                     square=False)
    
    # Customize the plot
    # plt.title('AI Framework Coverage of Trustworthy AI Threats\n(Darker = Less Coverage)', 
    #           fontsize=16, fontweight='bold', pad=20)
    
    plt.xlabel('Trustworthy AI Frameworks/Guidelines', fontsize=12, fontweight='bold')
    plt.ylabel('Threat Categories', fontsize=12, fontweight='bold')
    
    # Rotate x-axis labels for better readability
    plt.xticks(rotation=45, ha='right')
    plt.yticks(rotation=0)
    
    # Adjust colorbar
    colorbar = ax.collections[0].colorbar
    colorbar.set_ticks([0, 1, 2, 3])
    colorbar.set_ticklabels(['Fully Addressed (0)', 'Mostly Addressed (1)', 'Partially Addressed (2)', 'Not Addressed (3)'])
    
    # Tight layout to prevent label cutoff
    plt.tight_layout()
    
    # Save the plot
    plt.savefig(output_file, dpi=300, bbox_inches='tight', 
                facecolor='white', edgecolor='none')
    
    # Also save as PDF for publication quality
    pdf_file = output_file.replace('output/png/', 'output/pdf/').replace('.png', '.pdf')
    plt.savefig(pdf_file, dpi=300, bbox_inches='tight', 
                facecolor='white', edgecolor='none')
    
    print(f"Heat map saved as:")
    print(f"  - {output_file}")
    print(f"  - {pdf_file}")
    
    # Show the plot (only in interactive environments)
    try:
        plt.show()
    except:
        pass  # Ignore in non-interactive environments
    
    return plt.gcf()

def compute_threat_coverage_totals(threats, data_matrix):
    """
    Compute per-threat coverage totals by summing scores across all frameworks.
    
    Args:
        threats (list): List of threat categories
        data_matrix (numpy.ndarray): Numerical coverage data
        
    Returns:
        pd.Series: Series with threat names as index and coverage totals as values
    """
    # Sum across columns (frameworks) for each threat
    threat_totals = np.sum(data_matrix, axis=1)
    
    # Create a pandas Series for easier manipulation
    threat_coverage_series = pd.Series(threat_totals, index=threats, name='Coverage Total')
    
    return threat_coverage_series

def create_gap_analysis_charts(threat_coverage_totals, output_file='output/png/threats_rank.png'):
    """
    Create three bar charts showing threat coverage totals.
    
    Args:
        threat_coverage_totals (pd.Series): Series with threats and their coverage totals
        output_file (str): Output file name for the charts
    """
    # Set up the plot style
    plt.style.use('default')
    
    # Create figure with 3 subplots in a row
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(24, 8))
    
    # Chart 1: Original order (same as heatmap)
    threats_original = threat_coverage_totals.index
    totals_original = threat_coverage_totals.values
    
    bars1 = ax1.bar(range(len(threats_original)), totals_original, 
                   color='steelblue', alpha=0.7)
    ax1.set_title('Coverage Gap Scores by Threat\n(Original Order)', fontsize=14, fontweight='bold')
    ax1.set_xlabel('Threat Categories', fontsize=12)
    ax1.set_ylabel('Coverage Gap Score (Higher = Less Covered)', fontsize=12)
    ax1.set_xticks(range(len(threats_original)))
    ax1.set_xticklabels(threats_original, rotation=45, ha='right')
    
    # Add totals on bars
    for i, (bar, total) in enumerate(zip(bars1, totals_original)):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                str(int(total)), ha='center', va='bottom', fontweight='bold')
    
    # Chart 2: Sorted descending by total (least covered on right, most uncovered on left)
    sorted_threats = threat_coverage_totals.sort_values(ascending=False)
    threats_sorted = sorted_threats.index
    totals_sorted = sorted_threats.values
    
    bars2 = ax2.bar(range(len(threats_sorted)), totals_sorted,
                   color='steelblue', alpha=0.7)
    ax2.set_title('Coverage Gap Scores by Threat\n(Sorted: Most Uncovered Left)', fontsize=14, fontweight='bold')
    ax2.set_xlabel('Threat Categories', fontsize=12)
    ax2.set_ylabel('Coverage Gap Score (Higher = Less Covered)', fontsize=12)
    ax2.set_xticks(range(len(threats_sorted)))
    ax2.set_xticklabels(threats_sorted, rotation=45, ha='right')
    
    # Add totals on bars
    for i, (bar, total) in enumerate(zip(bars2, totals_sorted)):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                str(int(total)), ha='center', va='bottom', fontweight='bold')
    
    # Chart 3: Top 5 highest totals (most uncovered) - sorted highest to lowest from left to right
    top5_threats = threat_coverage_totals.nlargest(5)
    # Explicitly sort from highest to lowest (most uncovered on left)
    top5_sorted = top5_threats.sort_values(ascending=False)
    # If totals tie, sort by threat name A→Z within each score group for deterministic ordering
    tied_groups = []
    for score in sorted(top5_sorted.unique(), reverse=True):  # Highest scores first
        same_score = top5_sorted[top5_sorted == score].sort_index()  # A→Z within same score
        tied_groups.extend(same_score.items())
    top5_sorted = pd.Series(dict(tied_groups))
    
    threats_top5 = top5_sorted.index
    totals_top5 = top5_sorted.values
    
    bars3 = ax3.bar(range(len(threats_top5)), totals_top5,
                   color='crimson', alpha=0.7)
    ax3.set_title('Top 5 Lowest-Covered Threats\n(Most Uncovered Left)', fontsize=14, fontweight='bold')
    ax3.set_xlabel('Threat Categories', fontsize=12)
    ax3.set_ylabel('Coverage Gap Score (Higher = Less Covered)', fontsize=12)
    ax3.set_xticks(range(len(threats_top5)))
    ax3.set_xticklabels(threats_top5, rotation=45, ha='right')
    
    # Add totals on bars
    for i, (bar, total) in enumerate(zip(bars3, totals_top5)):
        ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                str(int(total)), ha='center', va='bottom', fontweight='bold')
    
    # Adjust layout to prevent label overlap
    plt.tight_layout()
    
    # Save the charts
    plt.savefig(output_file, dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    
    # Also save as PDF
    pdf_file = output_file.replace('output/png/', 'output/pdf/').replace('.png', '.pdf')
    plt.savefig(pdf_file, dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    
    print(f"\nGap analysis charts saved as:")
    print(f"  - {output_file}")
    print(f"  - {pdf_file}")
    
    # Show the plot (only in interactive environments)
    try:
        plt.show()
    except:
        pass  # Ignore in non-interactive environments
    
    plt.close()
    
    return top5_sorted

def create_chart_original_order(threat_coverage_totals, output_file='output/png/chart1_original_order.png'):
    """
    Create Chart 1: Coverage totals in original order (same as heatmap).
    
    Args:
        threat_coverage_totals (pd.Series): Series with threats and their coverage totals
        output_file (str): Output file name for the chart
    """
    # Ensure output directories exist
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    pdf_file = output_file.replace('output/png/', 'output/pdf/').replace('.png', '.pdf')
    os.makedirs(os.path.dirname(pdf_file), exist_ok=True)
    plt.style.use('default')
    fig, ax = plt.subplots(1, 1, figsize=(16, 8))
    
    # Chart 1: Original order (same as heatmap)
    threats_original = threat_coverage_totals.index
    totals_original = threat_coverage_totals.values
    
    bars = ax.bar(range(len(threats_original)), totals_original, 
                  color='steelblue', alpha=0.7)
    ax.set_title('Coverage Gap Scores by Threat (Original Order)\n', fontsize=16, fontweight='bold')
    ax.set_xlabel('Threat Categories', fontsize=14)
    ax.set_ylabel('Coverage Gap Score (Higher = Less Covered)\n', fontsize=14)
    ax.set_xticks(range(len(threats_original)))
    ax.set_xticklabels(threats_original, rotation=45, ha='right')
    
    # Add totals on bars
    for i, (bar, total) in enumerate(zip(bars, totals_original)):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                str(int(total)), ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    
    # Save the chart
    plt.savefig(output_file, dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    
    # Also save as PDF
    pdf_file = output_file.replace('output/png/', 'output/pdf/').replace('.png', '.pdf')
    plt.savefig(pdf_file, dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    
    print(f"Chart 1 (Original Order) saved as:")
    print(f"  - {output_file}")
    print(f"  - {pdf_file}")
    
    plt.close()

def create_chart_sorted_most_uncovered(threat_coverage_totals, output_file='output/png/chart2_sorted_most_uncovered.png'):
    """
    Create Chart 2: Coverage totals sorted with most uncovered on left.
    
    Args:
        threat_coverage_totals (pd.Series): Series with threats and their coverage totals
        output_file (str): Output file name for the chart
    """
    # Ensure output directories exist
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    pdf_file = output_file.replace('output/png/', 'output/pdf/').replace('.png', '.pdf')
    os.makedirs(os.path.dirname(pdf_file), exist_ok=True)
    plt.style.use('default')
    fig, ax = plt.subplots(1, 1, figsize=(16, 8))
    
    # Chart 2: Sorted descending by total (most uncovered on left)
    sorted_threats = threat_coverage_totals.sort_values(ascending=False)
    threats_sorted = sorted_threats.index
    totals_sorted = sorted_threats.values
    
    bars = ax.bar(range(len(threats_sorted)), totals_sorted,
                  color='steelblue', alpha=0.7)
    ax.set_title('Coverage Gap Scores by Threat (Sorted: Most Uncovered Left)\n', fontsize=16, fontweight='bold')
    ax.set_xlabel('Threat Categories', fontsize=14)
    ax.set_ylabel('Coverage Gap Score (Higher = Less Covered)\n', fontsize=14)
    ax.set_xticks(range(len(threats_sorted)))
    ax.set_xticklabels(threats_sorted, rotation=45, ha='right')
    
    # Add totals on bars
    for i, (bar, total) in enumerate(zip(bars, totals_sorted)):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                str(int(total)), ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    
    # Save the chart
    plt.savefig(output_file, dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    
    # Also save as PDF
    pdf_file = output_file.replace('output/png/', 'output/pdf/').replace('.png', '.pdf')
    plt.savefig(pdf_file, dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    
    print(f"Chart 2 (Sorted: Most Uncovered Left) saved as:")
    print(f"  - {output_file}")
    print(f"  - {pdf_file}")
    
    plt.close()

def create_chart_top5_threats(threat_coverage_totals, output_file='output/png/chart3_top5_threats.png'):
    """
    Create Chart 3: Top 5 lowest-covered threats with most uncovered on left.
    
    Args:
        threat_coverage_totals (pd.Series): Series with threats and their coverage totals
        output_file (str): Output file name for the chart
    """
    # Ensure output directories exist
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    pdf_file = output_file.replace('output/png/', 'output/pdf/').replace('.png', '.pdf')
    os.makedirs(os.path.dirname(pdf_file), exist_ok=True)
    plt.style.use('default')
    fig, ax = plt.subplots(1, 1, figsize=(12, 8))
    
    # Chart 3: Top 5 highest totals (most uncovered) - sorted highest to lowest from left to right
    top5_threats = threat_coverage_totals.nlargest(5)
    # Explicitly sort from highest to lowest (most uncovered on left)
    top5_sorted = top5_threats.sort_values(ascending=False)
    # If totals tie, sort by threat name A→Z within each score group for deterministic ordering
    tied_groups = []
    for score in sorted(top5_sorted.unique(), reverse=True):  # Highest scores first
        same_score = top5_sorted[top5_sorted == score].sort_index()  # A→Z within same score
        tied_groups.extend(same_score.items())
    top5_sorted = pd.Series(dict(tied_groups))
    
    threats_top5 = top5_sorted.index
    totals_top5 = top5_sorted.values
    
    bars = ax.bar(range(len(threats_top5)), totals_top5,
                  color='crimson', alpha=0.7, width=0.6)
    ax.set_title('Top 5 Lowest-Covered Threats (Most Uncovered Left)\n', fontsize=16, fontweight='bold')
    ax.set_xlabel('Threat Categories', fontsize=14)
    ax.set_ylabel('Coverage Gap Score (Higher = Less Covered)\n', fontsize=14)
    ax.set_xticks(range(len(threats_top5)))
    ax.set_xticklabels(threats_top5, rotation=45, ha='right')
    
    # Add totals on bars
    for i, (bar, total) in enumerate(zip(bars, totals_top5)):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                str(int(total)), ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    
    # Save the chart
    plt.savefig(output_file, dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    
    # Also save as PDF
    pdf_file = output_file.replace('output/png/', 'output/pdf/').replace('.png', '.pdf')
    plt.savefig(pdf_file, dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    
    print(f"Chart 3 (Top 5 Threats) saved as:")
    print(f"  - {output_file}")
    print(f"  - {pdf_file}")
    
    plt.close()
    
    return top5_sorted

def create_chart_focused_ranking(threat_coverage_totals, output_file='output/png/chart4_focused_ranking.png'):
    """
    Create Chart 4: Sorted chart with scientifically-based gap tiers.
    
    Tier definitions based on average coverage score across 6 frameworks:
    - High Gap (11+): Score ≥11 means avg ≥1.83 (approaching "Partially Addressed")
    - Moderate Gap (7-10): Score 7-10 means avg 1.17-1.67 (mixed coverage)  
    - Low Gap (0-6): Score ≤6 means avg ≤1.0 (mostly "Mostly Addressed")
    
    Args:
        threat_coverage_totals (pd.Series): Series with threats and their coverage totals
        output_file (str): Output file name for the chart
    """
    # Ensure output directories exist
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    pdf_file = output_file.replace('output/png/', 'output/pdf/').replace('.png', '.pdf')
    os.makedirs(os.path.dirname(pdf_file), exist_ok=True)
    plt.style.use('default')
    fig, ax = plt.subplots(1, 1, figsize=(16, 8))
    
    # Sort descending by total (most uncovered on left)
    sorted_threats = threat_coverage_totals.sort_values(ascending=False)
    threats_sorted = sorted_threats.index
    totals_sorted = sorted_threats.values
    
    # Create color array based on scientifically-defined gap tiers
    colors = []
    for total in totals_sorted:
        if total >= 11:  # High Gap (Critical): avg ≥1.83
            colors.append('crimson')
        elif total >= 7:  # Moderate Gap: avg 1.17-1.67
            colors.append('steelblue')
        else:  # Low Gap (0-6): avg ≤1.0
            colors.append('green')
    
    bars = ax.bar(range(len(threats_sorted)), totals_sorted,
                  color=colors, alpha=0.7)
    ax.set_title('Coverage Gap Scores by Threat (Gap Tier Classification)\n', fontsize=16, fontweight='bold')
    ax.set_xlabel('Threat Categories', fontsize=14)
    ax.set_ylabel('Coverage Gap Score (Higher = Less Covered)\n', fontsize=14)
    ax.set_xticks(range(len(threats_sorted)))
    ax.set_xticklabels(threats_sorted, rotation=45, ha='right')
    
    # Add totals on bars
    for i, (bar, total) in enumerate(zip(bars, totals_sorted)):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                str(int(total)), ha='center', va='bottom', fontweight='bold')
    
    # Add legend to explain scientifically-based tiers
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='crimson', alpha=0.7, label='High Gap (Score 11+)'),
        Patch(facecolor='steelblue', alpha=0.7, label='Moderate Gap (Score 7-10)'),
        Patch(facecolor='green', alpha=0.7, label='Low Gap (Score 0-6)')
    ]
    ax.legend(handles=legend_elements, loc='upper right')
    
    plt.tight_layout()
    
    # Save the chart
    plt.savefig(output_file, dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    
    # Also save as PDF
    pdf_file = output_file.replace('output/png/', 'output/pdf/').replace('.png', '.pdf')
    plt.savefig(pdf_file, dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    
    print(f"Chart 4 (Gap Tier Classification) saved as:")
    print(f"  - {output_file}")
    print(f"  - {pdf_file}")
    
    plt.close()

def create_summary_table(top5_threats, output_file='output/png/top5_threats_table.png'):
    """
    Create a summary table showing the Top 5 Lowest-Covered Threats.
    
    Args:
        top5_threats (pd.Series): Series with top 5 threats and their coverage totals
        output_file (str): Output file name for the table
    """
    # Ensure output directories exist
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    pdf_file = output_file.replace('output/png/', 'output/pdf/').replace('.png', '.pdf')
    os.makedirs(os.path.dirname(pdf_file), exist_ok=True)
    # Set up the plot style
    plt.style.use('default')
    
    # Create figure for the table
    fig, ax = plt.subplots(1, 1, figsize=(12, 6))
    ax.axis('tight')
    ax.axis('off')
    
    # Sort the threats from highest to lowest score (most uncovered to least uncovered)
    # This should show Prompt Injection (13) at rank 1, not rank 5
    sorted_top5 = top5_threats.sort_values(ascending=False)
    # If totals tie, sort by threat name A→Z within each score group for deterministic ordering
    tied_groups = []
    for score in sorted(sorted_top5.unique(), reverse=True):  # Highest scores first
        same_score = sorted_top5[sorted_top5 == score].sort_index()  # A→Z within same score
        tied_groups.extend(same_score.items())
    sorted_top5 = pd.Series(dict(tied_groups))
    
    # Prepare table data
    table_data = []
    for rank, (threat, total) in enumerate(sorted_top5.items(), 1):
        table_data.append([rank, threat, int(total)])
    
    # Create the table
    table = ax.table(cellText=table_data,
                    colLabels=['Rank', 'Threat', 'Coverage Total'],
                    cellLoc='left',
                    loc='center',
                    colColours=['lightblue', 'lightblue', 'lightblue'])
    
    # Style the table
    table.auto_set_font_size(False)
    table.set_fontsize(12)
    table.scale(1.2, 2)
    
    # Style header row
    for i in range(3):
        table[(0, i)].set_text_props(weight='bold', color='white')
        table[(0, i)].set_facecolor('steelblue')
    
    # Style data rows with alternating colors
    for i in range(1, len(table_data) + 1):
        if i % 2 == 0:
            for j in range(3):
                table[(i, j)].set_facecolor('lightgray')
        else:
            for j in range(3):
                table[(i, j)].set_facecolor('white')
    
    # Add title
    plt.title('Top 5 Lowest-Covered Threats\n(Highest Coverage Totals = Least Addressed)', 
              fontsize=16, fontweight='bold', pad=20)
    
    # Save the table
    plt.savefig(output_file, dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    
    # Also save as PDF
    pdf_file = output_file.replace('output/png/', 'output/pdf/').replace('.png', '.pdf')
    plt.savefig(pdf_file, dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    
    print(f"\nTop 5 threats table saved as:")
    print(f"  - {output_file}")
    print(f"  - {pdf_file}")
    
    # Show the plot (only in interactive environments)
    try:
        plt.show()
    except:
        pass  # Ignore in non-interactive environments
    
    plt.close()

def generate_gap_analysis_report(threats, data_matrix):
    """
    Generate a complete gap analysis report including charts and summary table.
    
    Args:
        threats (list): List of threat categories
        data_matrix (numpy.ndarray): Numerical coverage data
    """
    print("\n" + "="*60)
    print("GENERATING GAP ANALYSIS REPORT")
    print("="*60)
    
    # Step 1: Compute per-threat coverage totals
    print("\nComputing per-threat coverage totals...")
    threat_coverage_totals = compute_threat_coverage_totals(threats, data_matrix)
    
    # Step 2: Create individual charts
    print("Creating individual chart files...")
    create_chart_original_order(threat_coverage_totals, 'output/png/chart1_original_order.png')
    create_chart_sorted_most_uncovered(threat_coverage_totals, 'output/png/chart2_sorted_most_uncovered.png')
    top5_threats = create_chart_top5_threats(threat_coverage_totals, 'output/png/chart3_top5_threats.png')
    create_chart_focused_ranking(threat_coverage_totals, 'output/png/chart4_focused_ranking.png')
    
    # Step 3: Create summary table
    print("Creating summary table...")
    create_summary_table(top5_threats, 'output/png/top5_threats_table.png')
    
    # Step 4: Print gap analysis summary to console
    print("\n" + "="*60)
    print("GAP ANALYSIS SUMMARY")
    print("="*60)
    
    print(f"\nTop 5 Lowest-Covered Threats (Higher Total = Less Covered):")
    for rank, (threat, total) in enumerate(top5_threats.items(), 1):
        print(f"  {rank}. {threat:<35} Total: {int(total)}")
    
    # Additional insights
    print(f"\nGap Analysis Insights:")
    avg_coverage = threat_coverage_totals.mean()
    print(f"  • Average coverage total across all threats: {avg_coverage:.1f}")
    
    poorly_covered = threat_coverage_totals[threat_coverage_totals > avg_coverage]
    print(f"  • Number of threats above average (poorly covered): {len(poorly_covered)}")
    
    well_covered = threat_coverage_totals[threat_coverage_totals < avg_coverage]
    print(f"  • Number of threats below average (well covered): {len(well_covered)}")
    
    print(f"\n✓ Gap analysis report completed successfully!")
    print(f"  Generated files in output/ directories:")
    print(f"    Individual charts: chart1_original_order.png/pdf, chart2_sorted_most_uncovered.png/pdf, chart3_top5_threats.png/pdf, chart4_focused_ranking.png/pdf") 
    print(f"    Summary table: top5_threats_table.png/pdf")

def generate_summary_stats(threats, frameworks, data_matrix):
    """
    Generate and print summary statistics about framework coverage.
    
    Args:
        threats (list): List of threat categories
        frameworks (list): List of framework names  
        data_matrix (numpy.ndarray): Numerical coverage data
    """
    df = pd.DataFrame(data_matrix, index=threats, columns=frameworks)
    
    print("\n" + "="*60)
    print("FRAMEWORK COVERAGE SUMMARY STATISTICS")
    print("="*60)
    
    # Overall statistics (remember: 0=fully, 1=mostly, 2=partially, 3=not addressed)
    total_cells = data_matrix.size
    fully_addressed = np.sum(data_matrix == 0)  # 0 = Fully Addressed
    mostly_addressed = np.sum(data_matrix == 1)  # 1 = Mostly Addressed  
    partially_addressed = np.sum(data_matrix == 2)  # 2 = Partially Addressed
    not_addressed = np.sum(data_matrix == 3)  # 3 = Not Addressed
    
    print(f"\nOverall Coverage Distribution:")
    print(f"  Fully Addressed:     {fully_addressed:3d} ({fully_addressed/total_cells*100:.1f}%)")
    print(f"  Mostly Addressed:    {mostly_addressed:3d} ({mostly_addressed/total_cells*100:.1f}%)")
    print(f"  Partially Addressed: {partially_addressed:3d} ({partially_addressed/total_cells*100:.1f}%)")
    print(f"  Not Addressed:       {not_addressed:3d} ({not_addressed/total_cells*100:.1f}%)")
    
    # Framework rankings by average coverage (lower scores = better coverage)
    framework_averages = df.mean(axis=0).sort_values(ascending=True)  # Ascending for lower=better
    print(f"\nFramework Rankings (by average coverage):")
    for i, (framework, avg_score) in enumerate(framework_averages.items(), 1):
        print(f"  {i}. {framework:<12} {avg_score:.2f}")
    
    # Most and least covered threats (lower scores = better coverage)
    threat_averages = df.mean(axis=1)
    print(f"\nMost Comprehensively Addressed Threats:")
    bottom_threats = threat_averages.nsmallest(5)  # Smallest scores = best coverage
    for threat, avg_score in bottom_threats.items():
        print(f"  • {threat:<35} {avg_score:.2f}")

    print(f"\nLeast Addressed Threats:")
    top_threats = threat_averages.nlargest(5)  # Largest scores = worst coverage
    for threat, avg_score in top_threats.items():
        print(f"  • {threat:<35} {avg_score:.2f}")
    

def main():
    """
    Main function to perform comprehensive trustworthy AI framework coverage analysis.
    
    This function orchestrates the complete analysis workflow:
    1. Parses HTML table with coverage symbols
    2. Converts symbols to numerical gap scores  
    3. Generates framework coverage heat map
    4. Creates four gap analysis charts with different perspectives
    5. Produces scientific gap tier classification
    6. Generates summary table and statistical analysis
    
    Outputs publication-quality visualizations in both PNG and PDF formats.
    """
    # Define the path to the HTML file
    html_file = "Framework Coverage.html"
    
    try:
        print("Parsing HTML table...")
        threats, frameworks, coverage_data = parse_html_table(html_file)
        
        print(f"Found {len(threats)} threats and {len(frameworks)} frameworks")
        
        print("Converting symbols to numerical values...")
        data_matrix = convert_symbols_to_values(coverage_data)
        
        print("Generating heat map...")
        create_heatmap(threats, frameworks, data_matrix)
        
        # Generate summary statistics
        generate_summary_stats(threats, frameworks, data_matrix)
        
        # Generate gap analysis report
        generate_gap_analysis_report(threats, data_matrix)
        
        print("\nTrustworthy AI coverage analysis completed successfully!")
        
    except FileNotFoundError:
        print(f"Error: Could not find HTML file at '{html_file}'")
        print("Please ensure the file path is correct.")
    except Exception as e:
        print(f"Error: {str(e)}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())