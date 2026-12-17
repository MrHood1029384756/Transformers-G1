package com.example.examplemod;

import net.minecraft.resources.ResourceLocation;

import java.util.function.Supplier;

import net.minecraft.sounds.SoundEvent;

public record TransformerData(
        String name,
        ResourceLocation robotModel,
        ResourceLocation vehicleModel,
        ResourceLocation robotTexture,
        ResourceLocation vehicleTexture,
        ResourceLocation animations,
        float robotWidth,
        float robotHeight,
        float vehicleWidth,
        float vehicleHeight,
        Supplier<SoundEvent> transformSound,
        CombatStats stats,
        CombatStance combatStance,
        int vehicleSeats) {

    public static TransformerData of(String name,
                                     float robotWidth,
                                     float robotHeight,
                                     float vehicleWidth,
                                     float vehicleHeight,
                                     Supplier<SoundEvent> transformSound,
                                     CombatStats stats) {
        return new TransformerData(
                name,
                rl("geo/" + name + ".geo.json"),
                rl("geo/" + name + "_vehicle.geo.json"),
                rl("textures/entity/" + name + ".png"),
                rl("textures/entity/" + name + "_vehicle.png"),
                rl("animations/" + name + ".animation.json"),
                robotWidth,
                robotHeight,
                vehicleWidth,
                vehicleHeight,
                transformSound,
                stats,
                CombatStance.DEFAULT,
                vehicleSeatsFor(name));
    }

    private static int vehicleSeatsFor(String name) {
        return switch (name) {
            case "ratchet" -> 6;
            case "optimus_prime" -> 2;
            case "soundwave" -> 4;
            case "megatron" -> 2;
            default -> 0;
        };
    }

    private static ResourceLocation rl(String path) {
        return ResourceLocation.fromNamespaceAndPath(TransformersG1Mod.MODID, path);
    }
}
