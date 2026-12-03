# Options of the libraries' graph (`cmake --graphviz`), which scripts/dev.py docs publishes with the
# documentation as libraries.svg. cmake/doxygen.cmake copies this file into the build folder, where
# CMake looks for it.
set(GRAPHVIZ_GRAPH_NAME "CoffeeShop libraries")
# One graph of the whole project, not one per target.
set(GRAPHVIZ_GENERATE_PER_TARGET FALSE)
set(GRAPHVIZ_GENERATE_DEPENDERS FALSE)
# AllLayers only holds the precompiled headers: it isn't part of the architecture.
set(GRAPHVIZ_IGNORE_TARGETS "AllLayers")
