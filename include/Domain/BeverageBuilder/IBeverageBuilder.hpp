#ifndef IBEVERAGE_BUILDER_HPP
#define IBEVERAGE_BUILDER_HPP

#include "Domain/Beverages/IBeverage.hpp"
#include "Domain/Ingredients/Ingredient.hpp"

#include <memory>

namespace coffee_shop::domain
{
/// @brief Builds a beverage step by step (Builder pattern).
class IBeverageBuilder
{
public:
  /// @brief Allows deleting an implementation through this interface.
  virtual ~IBeverageBuilder() = default;

  /// @brief Takes the built beverage and resets the builder.
  /// @return The beverage. The caller becomes its owner.
  virtual std::unique_ptr<IBeverage> takeBeverage() = 0;

  /// @brief Starts a new beverage, discarding the one being built.
  virtual void reset() = 0;

  /// @brief Adds sugar to the beverage.
  /// @return True if it was added; false if this beverage doesn't accept it,
  /// and then the beverage is unchanged.
  virtual bool addSugar() = 0;

  /// @brief Adds a kind of milk to the beverage.
  /// @param typeOfMilk Ingredient::Milk, Ingredient::SoyMilk or
  /// Ingredient::Cream.
  /// @return True if it was added; false if this beverage doesn't accept it
  /// (e.g. it already has a kind of milk, or typeOfMilk isn't one), and then
  /// the beverage is unchanged.
  virtual bool addMilk(Ingredient typeOfMilk) = 0;

  /// @brief Adds honey to the beverage.
  /// @return True if it was added; false if this beverage doesn't accept it,
  /// and then the beverage is unchanged.
  virtual bool addHoney() = 0;

  /// @brief Adds lemon to the beverage.
  /// @return True if it was added; false if this beverage doesn't accept it,
  /// and then the beverage is unchanged.
  virtual bool addLemon() = 0;

  /// @brief Adds water to the beverage.
  /// @return True if it was added; false if this beverage doesn't accept it,
  /// and then the beverage is unchanged.
  virtual bool addWater() = 0;
};
} // namespace coffee_shop::domain

#endif // IBEVERAGE_BUILDER_HPP
