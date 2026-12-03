# CoffeeShop API

The public API of [CoffeeShop](https://github.com/joset15/CoffeeShop), a modern C++ (C++20)
project for Windows and Linux that implements Clean Architecture and classic GoF design patterns
on a small domain: drink orders in a coffee shop.

This site documents the headers in `include/`, layer by layer. The dependencies between the
layers point inward only, from Infrastructure to Domain, and two tests check it.

| Layer | Namespace | What it holds |
|---|---|---|
| Domain | `coffee_shop::domain` | Beverages, ingredients (Decorator), beverage and ingredient factories, builders and the director (Builder) |
| Application | `coffee_shop::application` | The use cases, their output ports and the order repository interface |
| InterfaceAdapters | `coffee_shop::interface_adapters` | The controller, the text presenter and the order repository |
| Infrastructure | `coffee_shop::infrastructure::ui` | The console menus |

Start from the **Namespaces** or the **Classes** in the menu. The class diagrams show the
patterns: for example, the ingredients that decorate an `IBeverage`, or the builders that derive
from `BeverageBuilderBase`. The [graph of the libraries](libraries.svg) shows how the layers link.

How the project is built, tested and organized:

- [README](https://github.com/joset15/CoffeeShop#readme)
- [AGENTS.md](https://github.com/joset15/CoffeeShop/blob/develop/AGENTS.md): the conventions,
  the build and the tests
- [Roadmap](https://github.com/joset15/CoffeeShop/blob/develop/docs/ROADMAP.md)
