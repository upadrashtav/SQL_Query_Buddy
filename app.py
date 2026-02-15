"""
AI Assisted MySQL Query Whisperer - Gradio Frontend
This module contains ONLY UI/presentation logic.
All business logic is delegated to the application service.
"""
import gradio as gr
from services.app_service import ApplicationService


# Initialize application service
print("Initializing AI Assisted MySQL Query Whisperer...")
app_service = ApplicationService(max_memory_turns=10)
print("Initialization complete!")


def handle_submit_query(user_question: str) -> tuple:
    """
    Handle query submission - delegates to application service.
    
    Args:
        user_question: User's natural language question
        
    Returns:
        Tuple of UI outputs
    """
    result = app_service.process_user_query(user_question)
    
    return (
        result["sql_query"],
        result["results_html"],
        result["insights"],
        result["explanation"],
        result["error_message"],
        "",  # Clear input field
        result["chat_history"],
        result.get("chart")  # Chart output
    )


def handle_clear_all() -> tuple:
    """
    Handle clear all action.
    
    Returns:
        Tuple of empty UI outputs
    """
    app_service.clear_all()
    return ("", "", "", "", "", "", None)


def handle_refresh_history() -> str:
    """
    Handle refresh history action.
    
    Returns:
        Formatted chat history
    """
    return app_service.get_chat_history()


def handle_refresh_schema() -> str:
    """
    Handle refresh schema action.
    
    Returns:
        Formatted schema information
    """
    return app_service.get_schema_info()


def handle_refresh_query_history() -> str:
    """
    Handle refresh query history action.
    
    Returns:
        Formatted query history
    """
    return app_service.get_query_history()


def handle_rerun_query(history_index: str) -> tuple:
    """
    Handle rerun query from history.
    
    Args:
        history_index: Index string from dropdown
        
    Returns:
        Tuple of UI outputs
    """
    try:
        index = int(history_index)
        result = app_service.rerun_query_by_index(index)
        return (
            result["sql_query"],
            result["results_html"],
            result["insights"],
            result["explanation"],
            result["error_message"],
            result["chat_history"],
            result.get("chart")
        )
    except ValueError:
        return ("", "", "", "", "Invalid history index", "", None)


def create_ui() -> gr.Blocks:
    """
    Create and configure the Gradio UI.
    
    Returns:
        Configured Gradio Blocks interface
    """
    with gr.Blocks(title="AI Assisted MySQL Query Whisperer") as demo:
        
        # Header
        gr.Markdown(
            """
            # 🔍 AI Assisted MySQL Query Whisperer
            ### Ask questions about your database in natural language!
            
            Enter your question below and get SQL queries, results, and AI-powered insights.
            """
        )
        
        with gr.Row():
            # Left Column - Input and Results
            with gr.Column(scale=3):
                # User Input Section
                with gr.Group():
                    gr.Markdown("### 💬 Ask Your Question")
                    user_input = gr.Textbox(
                        label="Natural Language Question",
                        placeholder="e.g., Show me the top 10 customers by total orders",
                        lines=3
                    )
                    
                    with gr.Row():
                        submit_btn = gr.Button("🚀 Submit Query", variant="primary", scale=3)
                        clear_btn = gr.Button("🗑️ Clear All", variant="secondary", scale=1)
                
                # SQL Query Output
                with gr.Group():
                    gr.Markdown("### 📝 Generated SQL Query")
                    sql_output = gr.Code(
                        label="SQL",
                        language="sql",
                        lines=5,
                        interactive=False
                    )
                
                # Results Table
                with gr.Group():
                    gr.Markdown("### 📊 Query Results")
                    results_output = gr.HTML(label="Results Table")
                
                # Chart Display
                with gr.Group():
                    gr.Markdown("### 📈 Visualization")
                    chart_output = gr.Plot(label="Chart")
            
            # Right Column - Side Panels
            with gr.Column(scale=2):
                # Database Schema Panel
                with gr.Accordion("📚 Database Schema", open=False):
                    schema_display = gr.Textbox(
                        label="Tables and Columns",
                        lines=15,
                        max_lines=20,
                        interactive=False,
                        value=app_service.get_schema_info()  # Load schema on startup
                    )
                    refresh_schema_btn = gr.Button("🔄 Refresh Schema", size="sm")
                
                # Query History Panel
                with gr.Accordion("📜 Query History", open=True):
                    query_history_display = gr.Textbox(
                        label="Recent Queries",
                        lines=10,
                        max_lines=15,
                        interactive=False,
                        value="No query history yet."  # Initial value
                    )
                    with gr.Row():
                        history_index_input = gr.Textbox(
                            label="History Index",
                            placeholder="Enter index (0, 1, 2...)",
                            scale=2
                        )
                        rerun_btn = gr.Button("▶️ Rerun", variant="primary", scale=1)
                    refresh_query_history_btn = gr.Button("🔄 Refresh History", size="sm")
                
                # AI Insights
                with gr.Group():
                    gr.Markdown("### 💡 AI Insights")
                    insights_output = gr.Markdown()
                
                # Explanation
                with gr.Group():
                    gr.Markdown("### 📖 Explanation")
                    explanation_output = gr.Markdown()
                
                # Status Messages
                with gr.Group():
                    gr.Markdown("### ⚠️ Messages")
                    error_output = gr.Markdown()
        
        # Chat History Section
        with gr.Group():
            gr.Markdown("### 💬 Chat History")
            chat_history_display = gr.Markdown(value="No chat history yet.")
            refresh_history_btn = gr.Button("🔄 Refresh Chat History")
        
        # Wire up event handlers
        submit_btn.click(
            fn=handle_submit_query,
            inputs=[user_input],
            outputs=[
                sql_output,
                results_output,
                insights_output,
                explanation_output,
                error_output,
                user_input,
                chat_history_display,
                chart_output
            ],
            api_name=False,
            queue=False
        )
        
        clear_btn.click(
            fn=handle_clear_all,
            outputs=[
                user_input,
                sql_output,
                results_output,
                insights_output,
                explanation_output,
                error_output,
                chart_output
            ],
            api_name=False,
            queue=False
        )
        
        refresh_history_btn.click(
            fn=handle_refresh_history,
            outputs=[chat_history_display],
            api_name=False,
            queue=False
        )
        
        refresh_schema_btn.click(
            fn=handle_refresh_schema,
            outputs=[schema_display],
            api_name=False,
            queue=False
        )
        
        refresh_query_history_btn.click(
            fn=handle_refresh_query_history,
            outputs=[query_history_display],
            api_name=False,
            queue=False
        )
        
        rerun_btn.click(
            fn=handle_rerun_query,
            inputs=[history_index_input],
            outputs=[
                sql_output,
                results_output,
                insights_output,
                explanation_output,
                error_output,
                chat_history_display,
                chart_output
            ],
            api_name=False,
            queue=False
        )
        
        # Allow Enter key to submit
        user_input.submit(
            fn=handle_submit_query,
            inputs=[user_input],
            outputs=[
                sql_output,
                results_output,
                insights_output,
                explanation_output,
                error_output,
                user_input,
                chat_history_display,
                chart_output
            ],
            api_name=False,
            queue=False
        )
    
    return demo


if __name__ == "__main__":
    # Create UI
    demo = create_ui()
    
    # Launch application with theme parameter in launch()
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True,
        inbrowser=False
    )
