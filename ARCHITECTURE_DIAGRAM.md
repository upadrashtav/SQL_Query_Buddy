# Architecture Diagram

## Refactored Layer Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        PRESENTATION LAYER                            │
│                           (app.py)                                   │
│  ┌───────────────────────────────────────────────────────────┐     │
│  │  Gradio UI Components                                      │     │
│  │  ├─ Input Fields                                          │     │
│  │  ├─ Buttons                                               │     │
│  │  ├─ Display Areas                                         │     │
│  │  └─ Event Handlers (delegates to services)               │     │
│  └───────────────────────────────────────────────────────────┘     │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             │ handle_submit_query()
                             │ handle_clear_all()
                             │ handle_refresh_history()
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         SERVICE LAYER                                │
│                    (services/*.py)                                   │
│  ┌──────────────────────────────────────────────────────────┐      │
│  │  ApplicationService (app_service.py)                      │      │
│  │  ┌────────────────────────────────────────────────┐      │      │
│  │  │ process_user_query()                           │      │      │
│  │  │  ├─ Validate input (utils)                     │      │      │
│  │  │  ├─ Add to chat (chat_service)                 │      │      │
│  │  │  ├─ Process query (query_service)              │      │      │
│  │  │  ├─ Format results (utils)                     │      │      │
│  │  │  └─ Return formatted data                      │      │      │
│  │  └────────────────────────────────────────────────┘      │      │
│  └──────────────────────────────────────────────────────────┘      │
│                                                                       │
│  ┌──────────────────────────────────────────────────────────┐      │
│  │  ChatService (chat_service.py)                            │      │
│  │  ├─ add_user_message()                                   │      │
│  │  ├─ add_assistant_message()                              │      │
│  │  ├─ get_history()                                        │      │
│  │  └─ clear_history()                                      │      │
│  └──────────────────────────────────────────────────────────┘      │
└────────────────────────┬──────────────────┬──────────────────────────┘
                         │                  │
                         │                  │ Uses
                         │                  ▼
                         │    ┌──────────────────────────────┐
                         │    │   QueryService                │
                         │    │   (query_service.py)          │
                         │    │   ├─ SQL Generation           │
                         │    │   ├─ Query Execution          │
                         │    │   ├─ Insight Generation       │
                         │    │   └─ Memory Management        │
                         │    └──────────────────────────────┘
                         │
                         │ Uses
                         ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        UTILITIES LAYER                               │
│                        (utils/*.py)                                  │
│  ┌──────────────────────────────────────────────────────────┐      │
│  │  Formatters (formatters.py)                               │      │
│  │  ├─ format_results_as_html()                             │      │
│  │  ├─ format_insights()                                    │      │
│  │  ├─ format_explanation()                                 │      │
│  │  ├─ format_chat_history()                                │      │
│  │  ├─ format_error_message()                               │      │
│  │  └─ format_assistant_response()                          │      │
│  └──────────────────────────────────────────────────────────┘      │
│                                                                       │
│  ┌──────────────────────────────────────────────────────────┐      │
│  │  Validators (validators.py)                               │      │
│  │  └─ validate_user_input()                                │      │
│  └──────────────────────────────────────────────────────────┘      │
└─────────────────────────────────────────────────────────────────────┘
```

## Data Flow Sequence

```
User Types Question
        │
        ▼
┌───────────────────┐
│   Gradio UI       │
│   (app.py)        │
└─────────┬─────────┘
          │
          │ handle_submit_query(question)
          ▼
┌───────────────────────────────────────────┐
│   ApplicationService                      │
│   (services/app_service.py)               │
└───┬───────────────────────────────────┬───┘
    │                                   │
    │ 1. validate_user_input()          │
    ▼                                   │
┌─────────────────┐                     │
│  Validators     │                     │
│  (utils)        │                     │
└─────────────────┘                     │
    │                                   │
    │ Valid? ─────────────────────────→ │
    │                                   │
    │ 2. add_user_message()             │
    ▼                                   │
┌─────────────────┐                     │
│  ChatService    │                     │
│  (services)     │                     │
└─────────────────┘                     │
    │                                   │
    │ 3. process_query()                │
    ▼                                   │
┌─────────────────────────┐             │
│  QueryService           │             │
│  ├─ SQL Generation      │             │
│  ├─ RAG Retrieval       │             │
│  ├─ Query Execution     │             │
│  └─ Insight Generation  │             │
└─────────────────────────┘             │
    │                                   │
    │ Results                           │
    │                                   │
    │ 4. format_*()                     │
    ▼                                   │
┌─────────────────┐                     │
│  Formatters     │                     │
│  (utils)        │                     │
└─────────────────┘                     │
    │                                   │
    │ Formatted Data ───────────────→   │
    │                                   │
    │ 5. add_assistant_message()        │
    ▼                                   │
┌─────────────────┐                     │
│  ChatService    │                     │
└─────────────────┘                     │
    │                                   │
    │ Complete ────────────────────────▶│
    │                                   │
    │ Return {                          │
    │   sql_query,                      │
    │   results_html,                   │
    │   insights,                       │
    │   explanation,                    │
    │   error_message,                  │
    │   chat_history                    │
    │ }                                 │
    ▼                                   ▼
┌───────────────────────────────────────────┐
│   Gradio UI Updates                       │
│   (app.py)                                │
└───────────────────────────────────────────┘
```

## Dependency Graph

```
app.py
  └─→ ApplicationService
        ├─→ ChatService
        │     └─→ (no dependencies)
        │
        ├─→ QueryService
        │     ├─→ SQLGenerator
        │     ├─→ InsightGenerator
        │     ├─→ ConversationMemory
        │     └─→ VectorStoreManager
        │
        ├─→ Formatters (utils)
        │     └─→ pandas
        │
        └─→ Validators (utils)
              └─→ (no dependencies)
```

## Layer Responsibilities

```
┌─────────────────────────────────────────────────────────────┐
│  PRESENTATION                                               │
│  ───────────────────────────────────────────────────────── │
│  ✓ Render UI components                                    │
│  ✓ Handle user interactions                                │
│  ✓ Display formatted data                                  │
│  ✗ NO business logic                                       │
│  ✗ NO data formatting                                      │
│  ✗ NO validation                                           │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  SERVICES                                                   │
│  ───────────────────────────────────────────────────────── │
│  ✓ Orchestrate business logic                             │
│  ✓ Coordinate between components                          │
│  ✓ Manage application state                               │
│  ✓ Handle errors                                           │
│  ✗ NO UI code                                              │
│  ✗ NO direct formatting                                    │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  UTILITIES                                                  │
│  ───────────────────────────────────────────────────────── │
│  ✓ Reusable functions                                      │
│  ✓ Data formatting                                         │
│  ✓ Input validation                                        │
│  ✓ Pure functions (no side effects)                       │
│  ✗ NO state management                                     │
│  ✗ NO business logic                                       │
└─────────────────────────────────────────────────────────────┘
```

## Communication Rules

```
✅ ALLOWED:
  Presentation → Services     (delegate actions)
  Services → Services         (coordinate)
  Services → Utils            (use utilities)
  Services → Core Components  (SQL, insights, etc.)

❌ NOT ALLOWED:
  Presentation → Core Components  (bypass services)
  Presentation → Utils            (bypass services for logic)
  Utils → Services                (utilities must be pure)
  Utils → Core Components         (utilities must be pure)
```

## Benefits Visualization

```
BEFORE REFACTORING:
┌─────────────────────────────┐
│      app.py (247 lines)     │
│  ┌─────────────────────┐    │
│  │ UI Code             │    │
│  ├─────────────────────┤    │
│  │ Business Logic      │    │
│  ├─────────────────────┤    │
│  │ Formatting          │    │
│  ├─────────────────────┤    │
│  │ Validation          │    │
│  ├─────────────────────┤    │
│  │ State Management    │    │
│  └─────────────────────┘    │
└─────────────────────────────┘
  ❌ Hard to test
  ❌ Hard to maintain
  ❌ Tightly coupled
  ❌ Not reusable

AFTER REFACTORING:
┌──────────┐  ┌──────────┐  ┌──────────┐
│   UI     │  │ Services │  │  Utils   │
│ (180 ln) │  │ (185 ln) │  │ (165 ln) │
└──────────┘  └──────────┘  └──────────┘
     │             │              │
     └─────────────┴──────────────┘
            Clean Separation
  ✅ Easy to test
  ✅ Easy to maintain
  ✅ Loosely coupled
  ✅ Highly reusable
```
