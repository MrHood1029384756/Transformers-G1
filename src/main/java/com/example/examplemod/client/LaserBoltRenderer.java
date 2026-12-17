package com.example.examplemod.client;

import com.example.examplemod.LaserBoltEntity;
import com.example.examplemod.TransformersG1Mod;

import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;

public class LaserBoltRenderer extends EntityRenderer<LaserBoltEntity> {
    private static final ResourceLocation TEXTURE = ResourceLocation.fromNamespaceAndPath(
            TransformersG1Mod.MODID, "textures/entity/ratchet.png");

    public LaserBoltRenderer(EntityRendererProvider.Context context) {
        super(context);
    }

    @Override
    public ResourceLocation getTextureLocation(LaserBoltEntity entity) {
        return TEXTURE;
    }
}
