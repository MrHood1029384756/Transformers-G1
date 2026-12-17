package com.example.examplemod.client;

import com.example.examplemod.BlasterItem;
import com.example.examplemod.TransformersG1Mod;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import org.joml.Matrix4f;
import software.bernie.geckolib.renderer.GeoItemRenderer;

public class BlasterGuiRenderer extends GeoItemRenderer<BlasterItem> {
    public BlasterGuiRenderer() {
        super(new EnergonHudAndCamera.BlasterGeoModel());
    }

    @Override
    public void renderByItem(ItemStack stack, ItemDisplayContext context, PoseStack poseStack,
                             MultiBufferSource bufferSource, int packedLight, int packedOverlay) {
        if (context == ItemDisplayContext.GUI) {
            drawSprite(stack, poseStack, bufferSource, packedLight);
            return;
        }
        super.renderByItem(stack, context, poseStack, bufferSource, packedLight, packedOverlay);
    }

    private void drawSprite(ItemStack stack, PoseStack poseStack, MultiBufferSource bufferSource, int packedLight) {
        ResourceLocation icon = TransformersG1Mod.id(
                "textures/item/" + BuiltInRegistries.ITEM.getKey(stack.getItem()).getPath() + "_icon.png");
        poseStack.pushPose();
        poseStack.last().pose().identity();
        Matrix4f matrix = poseStack.last().pose();
        VertexConsumer vc = bufferSource.getBuffer(RenderType.entityCutoutNoCull(icon));
        vertex(vc, matrix, -0.5F, -0.5F, 0.0F, 0.0F, 0.0F, packedLight);
        vertex(vc, matrix, -0.5F, 0.5F, 0.0F, 0.0F, 1.0F, packedLight);
        vertex(vc, matrix, 0.5F, 0.5F, 0.0F, 1.0F, 1.0F, packedLight);
        vertex(vc, matrix, 0.5F, -0.5F, 0.0F, 1.0F, 0.0F, packedLight);
        poseStack.popPose();
    }

    private static void vertex(VertexConsumer vc, Matrix4f matrix, float x, float y, float z,
                               float u, float v, int light) {
        vc.addVertex(matrix, x, y, z)
                .setColor(255, 255, 255, 255)
                .setUv(u, v)
                .setOverlay(OverlayTexture.NO_OVERLAY)
                .setLight(light)
                .setNormal(0.0F, 0.0F, 1.0F);
    }
}
