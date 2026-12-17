package com.example.examplemod.client;

import com.example.examplemod.RatchetEntity;
import com.example.examplemod.TransformerData;
import com.example.examplemod.TransformerRegistry;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class CraftformersModelRenderer extends GeoEntityRenderer<RatchetEntity> {
    public CraftformersModelRenderer(EntityRendererProvider.Context context) {
        super(context, new TransformerGeoModel());
    }

    public static class TransformerGeoModel extends GeoModel<RatchetEntity> {
        @Override
        public ResourceLocation getModelResource(RatchetEntity animatable) {
            TransformerData data = TransformerRegistry.RATCHET;
            return animatable.isVehicleForm() ? data.vehicleModel() : data.robotModel();
        }

        @Override
        public ResourceLocation getTextureResource(RatchetEntity animatable) {
            TransformerData data = TransformerRegistry.RATCHET;
            return animatable.isVehicleForm() ? data.vehicleTexture() : data.robotTexture();
        }

        @Override
        public ResourceLocation getAnimationResource(RatchetEntity animatable) {
            return TransformerRegistry.RATCHET.animations();
        }
    }
}
