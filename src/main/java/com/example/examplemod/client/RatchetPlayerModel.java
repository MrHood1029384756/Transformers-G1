package com.example.examplemod.client;

import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.GeoModel;

public class RatchetPlayerModel extends GeoModel<PlayerRatchetAnimatable> {
    public static String safeName(PlayerRatchetAnimatable animatable) {
        String name = animatable.transformerName();
        return switch (name) {
            case "optimus_prime", "megatron", "soundwave", "ratchet" -> name;
            default -> "ratchet";
        };
    }

    @Override
    public ResourceLocation getModelResource(PlayerRatchetAnimatable animatable) {
        String name = safeName(animatable);
        if ("optimus_prime".equals(name)) {
            return rl("geo/optimus_prime.geo.json");
        }
        return animatable.currentForm() == 1
                ? rl("geo/" + name + "_vehicle.geo.json")
                : rl("geo/" + name + ".geo.json");
    }

    @Override
    public ResourceLocation getTextureResource(PlayerRatchetAnimatable animatable) {
        String name = safeName(animatable);
        if ("optimus_prime".equals(name)) {
            return rl("textures/entity/optimus_prime.png");
        }
        return animatable.currentForm() == 1
                ? rl("textures/entity/" + name + "_vehicle.png")
                : rl("textures/entity/" + name + ".png");
    }

    @Override
    public ResourceLocation getAnimationResource(PlayerRatchetAnimatable animatable) {
        return rl("animations/" + safeName(animatable) + ".animation.json");
    }

    private static ResourceLocation rl(String path) {
        return ResourceLocation.fromNamespaceAndPath(com.example.examplemod.TransformersG1Mod.MODID, path);
    }
}
