# The Clean Architecture layers, from the innermost to the outermost. Each layer may depend on
# itself and on the layers before it, never on those after it (see "Project overview" in
# AGENTS.md). A layer's headers are in include/<Layer>/ and its sources in src/<Layer>/.
# A new layer is added here, in its place.
set(LAYERS Domain Application InterfaceAdapters Infrastructure)
