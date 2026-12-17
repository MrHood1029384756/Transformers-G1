package com.example.examplemod.client;

import com.example.examplemod.LaserBoltEntity;
import com.example.examplemod.TransformersG1Mod;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class LaserBoltRenderer extends GeoEntityRenderer<LaserBoltEntity> {
    public LaserBoltRenderer(EntityRendererProvider.Context context) {
        super(context, new LaserBoltGeoModel());
    }

    public static class LaserBoltGeoModel extends GeoModel<LaserBoltEntity> {
        @Override
        public ResourceLocation getModelResource(LaserBoltEntity animatable) {
            return rl("geo/laser_blue.geo.json");
        }

        @Override
        public ResourceLocation getTextureResource(LaserBoltEntity animatable) {
            return rl("textures/entity/laser_blue.png");
        }

        @Override
        public ResourceLocation getAnimationResource(LaserBoltEntity animatable) {
            return rl("animations/ion_blaster.animation.json");
        }
    }

    private static ResourceLocation rl(String path) {
        return ResourceLocation.fromNamespaceAndPath(TransformersG1Mod.MODID, path);
    }
}
