package com.example.examplemod.client;

import com.example.examplemod.MedStationEntity;
import com.example.examplemod.TransformersG1Mod;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class MedStationRenderer extends GeoEntityRenderer<MedStationEntity> {
    public MedStationRenderer(EntityRendererProvider.Context context) {
        super(context, new MedStationGeoModel());
    }

    public static class MedStationGeoModel extends GeoModel<MedStationEntity> {
        @Override
        public ResourceLocation getModelResource(MedStationEntity animatable) {
            return TransformersG1Mod.id("geo/med_station.geo.json");
        }

        @Override
        public ResourceLocation getTextureResource(MedStationEntity animatable) {
            return TransformersG1Mod.id("textures/entity/med_station.png");
        }

        @Override
        public ResourceLocation getAnimationResource(MedStationEntity animatable) {
            return TransformersG1Mod.id("animations/med_station.animation.json");
        }
    }
}
