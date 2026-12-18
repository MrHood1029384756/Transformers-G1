package com.g1transformers.mod;

import java.util.Locale;

public enum TransformerCharacter {
    NONE(1.8F, 1.0F, 0.6F, 1.8F),
    OPTIMUS(8.0F, 8.0F / 1.8F, 2.5F, 3.0F),
    RATCHET(6.0F, 6.0F / 1.8F, 2.0F, 2.0F),
    STARSCREAM(6.0F, 6.0F / 1.8F, 2.0F, 3.0F),
    SOUNDWAVE(6.0F, 6.0F / 1.8F, 0.875F, 0.875F);

    public static final TransformerCharacter[] VALUES = values();

    private final float robotHeightMeters;
    private final float scaleMultiplier;
    private final float vehicleWidth;
    private final float vehicleHeight;

    TransformerCharacter(float robotHeightMeters, float scaleMultiplier, float vehicleWidth, float vehicleHeight) {
        this.robotHeightMeters = robotHeightMeters;
        this.scaleMultiplier = scaleMultiplier;
        this.vehicleWidth = vehicleWidth;
        this.vehicleHeight = vehicleHeight;
    }

    public float robotHeightMeters() {
        return this.robotHeightMeters;
    }

    public float scaleMultiplier() {
        return this.scaleMultiplier;
    }

    public float vehicleWidth() {
        return this.vehicleWidth;
    }

    public float vehicleHeight() {
        return this.vehicleHeight;
    }

    public static TransformerCharacter byIndex(int index) {
        return VALUES[Math.floorMod(index, VALUES.length)];
    }

    public boolean isTransformer() {
        return this != NONE;
    }

    public String animPrefix() {
        return name().toLowerCase(Locale.ROOT);
    }

    public String translationKey() {
        return "character." + G1TransformersMod.MODID + "." + animPrefix();
    }

    public static TransformerCharacter byName(String name) {
        try {
            return valueOf(name.toUpperCase(Locale.ROOT));
        } catch (IllegalArgumentException e) {
            return NONE;
        }
    }

    public TransformerCharacter next() {
        return VALUES[(ordinal() + 1) % VALUES.length];
    }
}
