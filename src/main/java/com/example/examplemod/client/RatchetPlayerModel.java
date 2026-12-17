package com.example.examplemod.client;

import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.GeoModel;

public class RatchetPlayerModel extends GeoModel<PlayerRatchetAnimatable> {
    @Override
    public ResourceLocation getModelResource(PlayerRatchetAnimatable animatable) {
        return animatable.currentForm() == 1
                ? rl("geo/ratchet_vehicle.geo.json")
                : rl("geo/ratchet.geo.json");
    }

    @Override
    public ResourceLocation getTextureResource(PlayerRatchetAnimatable animatable) {
        return animatable.currentForm() == 1
                ? rl("textures/entity/ratchet_vehicle.png")
                : rl("textures/entity/ratchet.png");
    }

    @Override
    public ResourceLocation getAnimationResource(PlayerRatchetAnimatable animatable) {
        return rl("animations/ratchet.animation.json");
    }

    private static ResourceLocation rl(String path) {
        return ResourceLocation.fromNamespaceAndPath(com.example.examplemod.TransformersG1Mod.MODID, path);
    }
}
