import networkx as nx

from pyvis.network import Network


def create_impact_graph(impacts):
    """
    Create a directed graph from PolicyPulse impact results.

    Nodes:
        Change, category, stakeholder and action.

    Edges:
        Change -> Category
        Category -> Stakeholder
        Stakeholder -> Action
    """

    graph = nx.DiGraph()

    for index, impact in enumerate(impacts, start=1):

        change_id = f"CHANGE_{index}"

        heading = impact.get(
            "heading",
            "Unspecified clause"
        )

        category = impact.get(
            "category",
            "general"
        )

        severity = impact.get(
            "severity",
            "unknown"
        )

        # 1. Add policy change node.
        graph.add_node(
            change_id,
            label=heading,
            title=(
                f"Change: {impact.get('change_type')}\n"
                f"Severity: {severity}\n"
                f"Old: {impact.get('old_text', '')}\n"
                f"New: {impact.get('new_text', '')}"
            ),
            node_type="change",
            severity=severity
        )

        # 2. Add category node.
        category_id = f"CATEGORY_{category}"

        graph.add_node(
            category_id,
            label=category.title(),
            title=f"Impact category: {category}",
            node_type="category"
        )

        graph.add_edge(
            change_id,
            category_id,
            relation="classified_as"
        )

        # 3. Add stakeholder nodes.
        stakeholders = impact.get(
            "stakeholders",
            []
        )

        for stakeholder in stakeholders:

            stakeholder_id = (
                "STAKEHOLDER_"
                + stakeholder.lower().replace(" ", "_")
            )

            graph.add_node(
                stakeholder_id,
                label=stakeholder,
                title=f"Potential stakeholder: {stakeholder}",
                node_type="stakeholder"
            )

            graph.add_edge(
                category_id,
                stakeholder_id,
                relation="may_affect"
            )

        # 4. Add recommendation nodes.
        recommendations = impact.get(
            "recommendations",
            []
        )

        for action_index, action in enumerate(
            recommendations,
            start=1
        ):

            action_id = (
                f"ACTION_{index}_{action_index}"
            )

            graph.add_node(
                action_id,
                label=action,
                title=action,
                node_type="action"
            )

            graph.add_edge(
                change_id,
                action_id,
                relation="suggests_action"
            )

    return graph


def export_impact_graph(
    graph,
    output_path="impact_graph.html"
):
    """
    Export the NetworkX graph as an interactive HTML graph.
    """

    network = Network(
        height="750px",
        width="100%",
        directed=True,
        bgcolor="#101827",
        font_color="white"
    )

    network.barnes_hut(
        gravity=-25000,
        central_gravity=0.3,
        spring_length=180,
        spring_strength=0.04,
        damping=0.09
    )

    colors = {
        "change": "#E8A838",
        "category": "#4A90E2",
        "stakeholder": "#28A879",
        "action": "#A78BFA"
    }

    for node_id, data in graph.nodes(data=True):

        node_type = data.get(
            "node_type",
            "change"
        )

        network.add_node(
            node_id,
            label=data.get("label", node_id),
            title=data.get("title", ""),
            color=colors.get(node_type, "#999999"),
            shape="dot",
            size=25
        )

    for source, target, data in graph.edges(data=True):

        network.add_edge(
            source,
            target,
            title=data.get("relation", "")
        )

    network.write_html(
        output_path,
        notebook=False
    )

    return output_path