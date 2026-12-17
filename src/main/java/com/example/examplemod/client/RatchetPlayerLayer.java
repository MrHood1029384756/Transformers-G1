package com.example.examplemod.client;

import com.example.examplemod.CombatStance;
import com.example.examplemod.RatchetArmorItem;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomData;
import software.bernie.geckolib.animation.AnimationState;
import software.bernie.geckolib.cache.object.BakedGeoModel;

public class RatchetPlayerLayer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
    private final RatchetPlayerGeoRenderer renderer = new RatchetPlayerGeoRenderer();

    public RatchetPlayerLayer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) {
        super(parent);
    }

    @Override
    public void render(PoseStack poseStack, MultiBufferSource bufferSource, int packedLight,
                       AbstractClientPlayer player, float limbSwing, float limbSwingAmount,
                       float partialTick, float ageInTicks, float netHeadYaw, float headPitch) {
        ItemStack chest = player.getItemBySlot(EquipmentSlot.CHEST);
        if (!(chest.getItem() instanceof RatchetArmorItem)) {
            return;
        }
        CompoundTag tag = readTag(chest);
        int form = tag.getInt("Form");
        CombatStance stance = readStance(tag);
        boolean axe = tag.getBoolean("Axe");
        PlayerRatchetAnimatable animatable = PlayerRatchetAnimatable.get(player.getUUID());
        if (animatable.lastSyncedForm() != form) {
            animatable.updateForm(form);
        }
        animatable.updateCombat(stance.ordinal(), axe);

        BakedGeoModel baked = this.renderer.getGeoModel().getBakedModel(
                this.renderer.getGeoModel().getModelResource(animatable));
        AnimationState<PlayerRatchetAnimatable> animState =
                new AnimationState<>(animatable, limbSwing, limbSwingAmount, partialTick, limbSwingAmount > 0.1F);
        this.renderer.getGeoModel().handleAnimations(animatable, 0L, animState, partialTick);

        if (stance == CombatStance.RANGED && form == 0) {
            baked.getBone("head").ifPresent(head ->
                    head.setRotX(headPitch * Mth.DEG_TO_RAD));
        }

        poseStack.pushPose();
        this.renderer.render(baked, poseStack, bufferSource, animatable, partialTick, packedLight);
        poseStack.popPose();
    }

    private static CombatStance readStance(CompoundTag tag) {
        int ordinal = tag.getInt("Stance");
        CombatStance[] values = CombatStance.values();
        return ordinal >= 0 && ordinal < values.length ? values[ordinal] : CombatStance.NONE;
    }

    private CompoundTag readTag(ItemStack chest) {
        CustomData data = chest.get(DataComponents.CUSTOM_DATA);
        if (data == null) {
            return new CompoundTag();
        }
        return data.copyTag();
    }
}
