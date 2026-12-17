package com.example.examplemod;

public record CombatStats(double maxHealth, double armor, double armorToughness,
                          double knockbackResistance, float safeFallDistance) {
    public static final CombatStats HEAVY = new CombatStats(80.0D, 20.0D, 12.0D, 0.85D, 30.0F);
    public static final CombatStats LIGHT = new CombatStats(60.0D, 16.0D, 8.0D, 0.65D, 30.0F);
}
