# The API documentation with Doxygen (BUILD_DOC): the public headers in include/, with
# docs/doxygen/mainpage.md as the main page. The target doc_doxygen writes <build>/docs/html.
# Only the settings that differ from Doxygen's defaults (and from those of doxygen_add_docs) are
# here; Doxygen writes the full Doxyfile in the build folder (Doxyfile.doc_doxygen).

# The same version locally and in the CI (.github/workflows/ci.yml), so both report the same
# warnings. Graphviz (dot) is optional: without it there are no diagrams.
set(DOXYGEN_REQUIRED_VERSION 1.18)
find_package(Doxygen REQUIRED OPTIONAL_COMPONENTS dot)
string(REGEX MATCH "^[0-9]+\\.[0-9]+" doxygen_minor_version "${DOXYGEN_VERSION}")
if(NOT doxygen_minor_version VERSION_EQUAL DOXYGEN_REQUIRED_VERSION)
  message(
    FATAL_ERROR
    "Doxygen ${DOXYGEN_REQUIRED_VERSION} is needed, but ${DOXYGEN_EXECUTABLE} is "
    "${DOXYGEN_VERSION}. See \"Setup\" in AGENTS.md."
  )
endif()
if(NOT TARGET Doxygen::dot)
  message(STATUS "Graphviz (dot) not found: the documentation will have no diagrams.")
endif()

# What it shows: the public API only, without private members or the implementation in src/.
set(DOXYGEN_FILE_PATTERNS *.hpp)
set(DOXYGEN_EXCLUDE ${PROJECT_SOURCE_DIR}/include/pch.h)
set(DOXYGEN_EXTRACT_ALL NO)
set(DOXYGEN_EXTRACT_PRIVATE NO)
set(DOXYGEN_USE_MDFILE_AS_MAINPAGE ${PROJECT_SOURCE_DIR}/docs/doxygen/mainpage.md)
# Paths from include/ (Domain/Beverages/Coffee.hpp), as the code includes them: no local folders.
set(DOXYGEN_STRIP_FROM_PATH ${PROJECT_SOURCE_DIR}/include ${PROJECT_SOURCE_DIR})
set(DOXYGEN_STRIP_FROM_INC_PATH ${PROJECT_SOURCE_DIR}/include)
set(DOXYGEN_BUILTIN_STL_SUPPORT YES)

# What it reports: everything undocumented in the public API, also a missing @param or @return.
# Any warning makes doc_doxygen fail, after printing all of them (as clang-tidy's findings).
set(DOXYGEN_QUIET YES)
set(DOXYGEN_WARN_IF_UNDOCUMENTED YES)
set(DOXYGEN_WARN_NO_PARAMDOC YES)
set(DOXYGEN_WARN_AS_ERROR FAIL_ON_WARNINGS)

# The XML is for Coverxygen, which measures the documentation coverage (scripts/dev.py docs); it
# isn't published.
set(DOXYGEN_GENERATE_XML YES)

# How it looks.
set(DOXYGEN_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/docs)
set(DOXYGEN_GENERATE_TREEVIEW YES)
set(DOXYGEN_DOT_IMAGE_FORMAT svg)
# Class diagrams as in UML, with their attributes and methods: they show the patterns.
set(DOXYGEN_UML_LOOK YES)

# The options of the libraries' graph (scripts/dev.py docs), where `cmake --graphviz` looks for them.
configure_file(
  ${PROJECT_SOURCE_DIR}/cmake/CMakeGraphVizOptions.cmake
  ${CMAKE_BINARY_DIR}/CMakeGraphVizOptions.cmake
  COPYONLY
)

doxygen_add_docs(
  doc_doxygen
  ${PROJECT_SOURCE_DIR}/include
  ${PROJECT_SOURCE_DIR}/docs/doxygen/mainpage.md
  ${PROJECT_SOURCE_DIR}/docs/doxygen/namespaces.dox
  COMMENT "Generating the API documentation with Doxygen"
)
