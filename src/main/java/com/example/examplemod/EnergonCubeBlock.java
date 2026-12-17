package com.example.examplemod;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

public class EnergonCubeBlock extends Block {
    public EnergonCubeBlock() {
        super(Properties.of()
                .mapColor(net.minecraft.world.level.material.MapColor.COLOR_PURPLE)
                .strength(1.0F)
                .sound(net.minecraft.world.level.block.SoundType.AMETHYST)
                .lightLevel(state -> 10));
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos,
                                               Player player, BlockHitResult hit) {
        if (!level.isClientSide) {
            float energon = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).energon();
            float missing = TransformerActionHandler.ENERGON_MAX - energon;
            if (missing <= 0.01F) {
                player.displayClientMessage(Component.translatable("message.transformers_g1.energon_full"), true);
                return InteractionResult.CONSUME;
            }
            float restored = Math.min(TransformerActionHandler.ENERGON_RATION_VALUE, missing);
            TransformerActionHandler.addEnergon(player, restored);
            level.playSound(null, pos, TransformerRegistry.ENERGON_PICKUP_SOUND.get(),
                    SoundSource.BLOCKS, 1.0F, 1.2F);
            level.addParticle(ParticleTypes.END_ROD,
                    pos.getX() + 0.5D, pos.getY() + 0.9D, pos.getZ() + 0.5D, 0.0D, 0.05D, 0.0D);
            player.displayClientMessage(Component.translatable(
                    "message.transformers_g1.energon_restored", restored), true);
            level.destroyBlock(pos, false);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
