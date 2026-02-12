"""Entry point for langgraph dev — exposes the graph."""

from src.recommendation import recommendation_graph

graph = recommendation_graph.compile()
