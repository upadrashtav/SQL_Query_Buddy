"""
Chart Generator - Creates charts from query results.
"""
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from typing import Optional, Tuple


class ChartGenerator:
    """Generates charts from query results."""
    
    def __init__(self):
        """Initialize chart generator."""
        pass
    
    def _should_create_chart(self, df: pd.DataFrame) -> Tuple[bool, str]:
        """
        Determine if a chart should be created and what type.
        
        Args:
            df: DataFrame with query results
            
        Returns:
            Tuple of (should_create, chart_type)
        """
        if df is None or df.empty:
            return False, ""
        
        # Need at least 2 columns for meaningful chart
        if len(df.columns) < 2:
            return False, ""
        
        # Don't create charts for large datasets (too cluttered)
        if len(df) > 50:
            return False, ""
        
        # Check for numeric columns
        numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
        
        if not numeric_cols:
            return False, ""
        
        # If we have exactly 2 columns and one is numeric, create bar chart
        if len(df.columns) == 2 and len(numeric_cols) == 1:
            return True, "bar"
        
        # If we have time-series like data, create line chart
        first_col = str(df.columns[0]).lower()
        if any(keyword in first_col for keyword in ['date', 'time', 'year', 'month', 'day']):
            if len(numeric_cols) > 0:
                return True, "line"
        
        # Multiple numeric columns - create bar chart
        if len(numeric_cols) >= 1 and len(df.columns) >= 2:
            return True, "bar"
        
        return False, ""
    
    def generate_chart(self, df: pd.DataFrame, title: str = "Query Results") -> Optional[go.Figure]:
        """
        Generate appropriate chart from DataFrame.
        
        Args:
            df: DataFrame with query results
            title: Chart title
            
        Returns:
            Plotly figure or None if no chart should be created
        """
        should_create, chart_type = self._should_create_chart(df)
        
        if not should_create:
            return None
        
        try:
            if chart_type == "bar":
                return self._create_bar_chart(df, title)
            elif chart_type == "line":
                return self._create_line_chart(df, title)
        except Exception as e:
            print(f"Error generating chart: {str(e)}")
            return None
        
        return None
    
    def _create_bar_chart(self, df: pd.DataFrame, title: str) -> go.Figure:
        """
        Create a bar chart from DataFrame.
        
        Args:
            df: DataFrame with query results
            title: Chart title
            
        Returns:
            Plotly bar chart figure
        """
        # Get first non-numeric column as x-axis
        non_numeric = df.select_dtypes(exclude=['int64', 'float64']).columns.tolist()
        numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
        
        if not numeric_cols:
            return None
        
        # Use first non-numeric column as labels, or index if none
        if non_numeric:
            x_col = non_numeric[0]
            x_data = df[x_col]
        else:
            x_data = df.index
        
        # Create bar chart with first numeric column
        y_col = numeric_cols[0]
        
        fig = go.Figure(data=[
            go.Bar(
                x=x_data,
                y=df[y_col],
                marker_color='rgb(55, 83, 109)',
                text=df[y_col],
                texttemplate='%{text:.2s}',
                textposition='auto',
            )
        ])
        
        fig.update_layout(
            title=title,
            xaxis_title=x_col if non_numeric else "Index",
            yaxis_title=y_col,
            template="plotly_white",
            height=400,
            margin=dict(l=50, r=50, t=50, b=50)
        )
        
        return fig
    
    def _create_line_chart(self, df: pd.DataFrame, title: str) -> go.Figure:
        """
        Create a line chart from DataFrame.
        
        Args:
            df: DataFrame with query results
            title: Chart title
            
        Returns:
            Plotly line chart figure
        """
        # Get numeric columns
        numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
        
        if not numeric_cols:
            return None
        
        # Use first column as x-axis
        x_col = df.columns[0]
        y_col = numeric_cols[0]
        
        fig = go.Figure(data=[
            go.Scatter(
                x=df[x_col],
                y=df[y_col],
                mode='lines+markers',
                marker=dict(size=8, color='rgb(55, 83, 109)'),
                line=dict(width=2, color='rgb(55, 83, 109)')
            )
        ])
        
        fig.update_layout(
            title=title,
            xaxis_title=x_col,
            yaxis_title=y_col,
            template="plotly_white",
            height=400,
            margin=dict(l=50, r=50, t=50, b=50)
        )
        
        return fig
