from modules.impact_graph import (
    create_impact_graph,
    export_impact_graph
)


def sample_impacts():

    return [
        {
            "heading": "Attendance Requirements",
            "change_type": "modified",
            "category": "eligibility",
            "severity": "high",
            "old_text": "Minimum attendance is 75%.",
            "new_text": "Minimum attendance is 80%.",
            "stakeholders": [
                "Students",
                "Admissions Office"
            ],
            "recommendations": [
                "Review attendance records.",
                "Communicate the revised requirement."
            ]
        }
    ]


def test_graph_creation():

    graph = create_impact_graph(sample_impacts())

    assert graph is not None
    assert graph.number_of_nodes() > 0


def test_change_node_exists():

    graph = create_impact_graph(sample_impacts())

    assert "CHANGE_1" in graph.nodes


def test_category_node_exists():

    graph = create_impact_graph(sample_impacts())

    assert "CATEGORY_eligibility" in graph.nodes


def test_stakeholder_nodes_exist():

    graph = create_impact_graph(sample_impacts())

    assert "STAKEHOLDER_students" in graph.nodes

    assert "STAKEHOLDER_admissions_office" in graph.nodes


def test_action_nodes_exist():

    graph = create_impact_graph(sample_impacts())

    assert "ACTION_1_1" in graph.nodes
    assert "ACTION_1_2" in graph.nodes


def test_graph_relationships():

    graph = create_impact_graph(sample_impacts())

    assert graph.has_edge(
        "CHANGE_1",
        "CATEGORY_eligibility"
    )

    assert graph.has_edge(
        "CATEGORY_eligibility",
        "STAKEHOLDER_students"
    )

    assert graph.has_edge(
        "CHANGE_1",
        "ACTION_1_1"
    )


def test_empty_graph():

    graph = create_impact_graph([])

    assert graph.number_of_nodes() == 0
    assert graph.number_of_edges() == 0


def test_export_graph(tmp_path):

    graph = create_impact_graph(sample_impacts())

    output_file = tmp_path / "test_graph.html"

    result = export_impact_graph(
        graph,
        str(output_file)
    )

    assert output_file.exists()
    assert result == str(output_file)
    assert output_file.stat().st_size > 0