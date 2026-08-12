let network = null;
let networkData = { nodes: new vis.DataSet([]), edges: new vis.DataSet([]) };

function initGraphVisualizer(filterType = "all") {
    const container = document.getElementById("graph-canvas");
    if (!container) return;

    const loadingSpinner = document.getElementById("graph-loading");
    if (loadingSpinner) loadingSpinner.style.display = "block";

    fetch(`/api/graph/data?type=${encodeURIComponent(filterType)}&limit=100`)
        .then(response => response.json())
        .then(data => {
            if (loadingSpinner) loadingSpinner.style.display = "none";

            const nodesDataSet = new vis.DataSet(data.nodes);
            const edgesDataSet = new vis.DataSet(data.edges);
            networkData = { nodes: nodesDataSet, edges: edgesDataSet };

            const options = {
                nodes: {
                    borderWidth: 2,
                    shadow: true,
                    font: { color: "#f8fafc", face: "Plus Jakarta Sans" }
                },
                edges: {
                    width: 1.5,
                    shadow: false,
                    smooth: { type: "continuous" }
                },
                physics: {
                    barnesHut: {
                        gravitationalConstant: -3000,
                        centralGravity: 0.3,
                        springLength: 110,
                        springConstant: 0.04
                    },
                    maxVelocity: 50,
                    solver: "barnesHut",
                    timestep: 0.5,
                    stabilization: { iterations: 150 }
                },
                interaction: {
                    hover: true,
                    tooltipDelay: 200,
                    navigationButtons: true,
                    keyboard: true
                }
            };

            network = new vis.Network(container, networkData, options);

            // Node selection handler
            network.on("selectNode", function(params) {
                if (params.nodes.length > 0) {
                    const nodeId = params.nodes[0];
                    const node = nodesDataSet.get(nodeId);
                    displayNodeDetails(node);
                }
            });

            network.on("deselectNode", function() {
                const infoBox = document.getElementById("node-info-card");
                if (infoBox) infoBox.style.display = "none";
            });
        })
        .catch(err => {
            console.error("Error loading graph data:", err);
            if (loadingSpinner) loadingSpinner.innerHTML = "<p class='text-danger'>Error loading network graph</p>";
        });
}

function displayNodeDetails(node) {
    const infoBox = document.getElementById("node-info-card");
    if (!infoBox) return;

    infoBox.style.display = "block";
    document.getElementById("info-title").innerText = node.label || "Entity";
    document.getElementById("info-group").innerText = node.group || "Node";
    document.getElementById("info-details").innerHTML = node.title || "No additional details";
}

function filterGraphNodes(type) {
    if (network) {
        initGraphVisualizer(type);
    }
}

function resetGraphZoom() {
    if (network) {
        network.fit({ animation: { duration: 500, easingFunction: "easeInOutQuad" } });
    }
}

function toggleGraphPhysics() {
    if (network) {
        const current = network.physics.options.enabled;
        network.setOptions({ physics: { enabled: !current } });
    }
}
