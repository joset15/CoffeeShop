#ifndef TEA_BLACK_BUILDER_HPP
#define TEA_BLACK_BUILDER_HPP

#include "Domain/BeverageBuilder/TeaBuilder.hpp"

namespace coffee_shop::domain
{
/// @brief Builds a black tea, with the rules of TeaBuilder.
class TeaBlackBuilder : public TeaBuilder
{
public:
  /// @brief Starts building a black tea.
  /// @param beverageFactory Creates the base black tea (not owned; must
  /// outlive the builder).
  /// @param ingredientFactory Creates the ingredients (not owned; must outlive
  /// the builder).
  TeaBlackBuilder(IBeverageFactory &beverageFactory,
                  IIngredientFactory &ingredientFactory)
      : TeaBuilder(beverageFactory, ingredientFactory)
  {
    resetImpl();
  }

  /// @brief Starts a new beverage, discarding the one being built.
  void reset() override { resetImpl(); }

protected:
  /// @brief Creates the base beverage and resets the builder state.
  void resetImpl();
};
} // namespace coffee_shop::domain

#endif // TEA_BLACK_BUILDER_HPP
