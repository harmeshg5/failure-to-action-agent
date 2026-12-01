 .gitignore                                         |  30 [32m++[m
 .streamlit/config.toml                             |   8 [32m+[m
 Hello.py                                           |   6 [32m+[m
 backend/agent_decision.py                          |  82 [32m++++[m
 backend/agent_executor.py                          | 154 [32m++++++++[m
 backend/agent_tools.py                             | 107 [32m++++++[m
 backend/ai_analyzer.py                             |  87 [32m+++++[m
 backend/approval_manager.py                        |  99 [32m+++++[m
 backend/incident_manager.py                        |  77 [32m++++[m
 backend/init.py                                    |   0
 backend/lifecycle_executor.py                      | 185 [32m+++++++++[m
 backend/main.py                                    | 207 [32m++++++++++[m
 backend/models.py                                  |  13 [32m+[m
 frontend/app.py                                    | 422 [32m+++++++++++++++++++++[m
 .../documents/notification_queue_failure.md        |  34 [32m++[m
 .../documents/payment_database_timeout.md          |  34 [32m++[m
 knowledge_base/documents/service_503.md            |  31 [32m++[m
 knowledge_base/ingest.py                           |  64 [32m++++[m
 knowledge_base/ingest_Old.py                       |  79 [32m++++[m
 knowledge_base/retriever.py                        |  75 [32m++++[m
 requirements.txt                                   |   8 [32m+[m
 simulator/failure_simulator.py                     | 103 [32m+++++[m
 tests/__init__.py                                  |   0
 tests/test_agent_safety.py                         |  47 [32m+++[m
 tests/test_ai_analyzer.py                          |  45 [32m+++[m
 tests/test_approval.py                             |  43 [32m+++[m
 tests/test_approval_lifecycle.py                   |  51 [32m+++[m
 tests/test_backend.py                              |  35 [32m++[m
 tests/test_incident_manager.py                     |  31 [32m++[m
 tests/test_lifecycle_executor.py                   |  60 [32m+++[m
 tests/test_rejection_lifecycle.py                  |  64 [32m++++[m
 31 files changed, 2281 insertions(+)
