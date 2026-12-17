package com.example.examplemod.client;

import com.example.examplemod.EnergonCubeBlockItem;
import com.example.examplemod.EnergonCubeBlockEntity;
import com.example.examplemod.TransformersG1Mod;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import software.bernie.geckolib.animation.AnimationState;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoBlockRenderer;
import software.bernie.geckolib.renderer.GeoItemRenderer;

public final class EnergonCubeRenderers {
    private EnergonCubeRenderers() {
    }

    public static class BlockRenderer extends GeoBlockRenderer<EnergonCubeBlockEntity> {
        public BlockRenderer() {
            super(new EnergonCubeBlockGeoModel());
        }

        @Override
        public RenderType getRenderType(EnergonCubeBlockEntity animatable, ResourceLocation texture,
                                        MultiBufferSource bufferSource, float partialTick) {
            return RenderType.entityTranslucent(texture);
        }
    }

    public static class ItemRenderer extends GeoItemRenderer<EnergonCubeBlockItem> {
        public ItemRenderer() {
            super(new ItemModel());
        }

        @Override
        public void renderByItem(ItemStack stack, ItemDisplayContext transformType, PoseStack poseStack,
                                 MultiBufferSource bufferSource, int packedLight, int packedOverlay) {
            ((ItemModel) this.model).sips = EnergonCubeBlockItem.getSips(stack);
            super.renderByItem(stack, transformType, poseStack, bufferSource, packedLight, packedOverlay);
        }
    }

    public static class ItemModel extends GeoModel<EnergonCubeBlockItem> {
        private int sips;

        @Override
        public ResourceLocation getModelResource(EnergonCubeBlockItem animatable) {
            return this.sips > 0
                    ? TransformersG1Mod.id("geo/energon_cube_full.geo.json")
                    : TransformersG1Mod.id("geo/energon_cube_empty.geo.json");
        }

        @Override
        public ResourceLocation getTextureResource(EnergonCubeBlockItem animatable) {
            return this.sips > 0
                    ? TransformersG1Mod.id("textures/block/energon_cube_full.png")
                    : TransformersG1Mod.id("textures/block/energon_cube_empty.png");
        }

        @Override
        public ResourceLocation getAnimationResource(EnergonCubeBlockItem animatable) {
            return TransformersG1Mod.id("animations/energon_cube.animation.json");
        }

        @Override
        public void setCustomAnimations(EnergonCubeBlockItem animatable, long instanceId,
                                        AnimationState<EnergonCubeBlockItem> animationState) {
            GeoBone core = getAnimationProcessor().getBone("energon_core");
            if (core == null) {
                return;
            }
            float fill = this.sips / (float) EnergonCubeBlockEntity.MAX_SIPS;
            float pulse = 1.0F + (float) Math.sin(System.currentTimeMillis() * 0.004D) * 0.05F;
            core.setScaleX((0.25F + 0.75F * fill) * pulse);
            core.setScaleY(Math.max(0.08F, 0.25F + 0.75F * fill) * pulse);
            core.setScaleZ((0.25F + 0.75F * fill) * pulse);
            core.setPosY((fill - 0.6F) * 4.0F);
        }
    }
}
