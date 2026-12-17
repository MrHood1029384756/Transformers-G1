package com.g1transformers.mod;

import java.util.Locale;

public enum TransformerCharacter {
    NONE,
    OPTIMUS,
    RATCHET,
    STARSCREAM;

    public static final TransformerCharacter[] VALUES = values();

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
