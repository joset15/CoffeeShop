#ifndef TEA_BUILDER_HPP
#define TEA_BUILDER_HPP

#include "Domain/BeverageBuilder/BeverageBuilderBase.hpp"

namespace coffee_shop::domain
{
/// @brief The rules shared by the tea builders: sugar, honey, and either one
/// kind of milk (milk, soy milk or cream) or lemon, not both; no water. Each
/// concrete tea (e.g. TeaBlackBuilder) creates its own base beverage.
class TeaBuilder : public BeverageBuilderBase
{
public:
  /// @brief Adds sugar to the beverage.
  /// @return Always true.
  bool addSugar() override;

  /// @brief Adds a kind of milk to the beverage.
  /// @param typeOfMilk Ingredient::Milk, Ingredient::SoyMilk or
  /// Ingredient::Cream.
  /// @return False if the tea already has a kind of milk or lemon, or if
  /// typeOfMilk isn't a kind of milk.
  bool addMilk(Ingredient typeOfMilk) override;

  /// @brief Adds honey to the beverage.
  /// @return Always true.
  bool addHoney() override;

  /// @brief Adds lemon to the beverage.
  /// @return False if the tea already has a kind of milk.
  bool addLemon() override;

  /// @brief A tea doesn't take water.
  /// @return Always false.
  bool addWater() override { return false; }

protected:
  /// @brief Only concrete teas (e.g. TeaBlackBuilder) create the base beverage.
  /// @param beverageFactory Creates the base beverages (not owned; must
  /// outlive the builder).
  /// @param ingredientFactory Creates the ingredients (not owned; must outlive
  /// the builder).
  TeaBuilder(IBeverageFactory &beverageFactory,
             IIngredientFactory &ingredientFactory)
      : BeverageBuilderBase(beverageFactory, ingredientFactory)
  {
    resetState();
  }

  /// @brief Resets the tea state (no milk, no lemon yet). Concrete teas call
  /// it from their own resetImpl().
  void resetState();

private:
  /// @brief True once a kind of milk has been added.
  bool m_HasMilk = false;

  /// @brief True once lemon has been added.
  bool m_HasLemon = false;
};
} // namespace coffee_shop::domain

#endif // TEA_BUILDER_HPP
