package com.example.examplemod;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import org.jetbrains.annotations.Nullable;

public class SoundwavePlayerBlock extends BaseEntityBlock {
    public SoundwavePlayerBlock(Properties properties) {
        super(properties);
    }

    public SoundwavePlayerBlock() {
        this(Properties.of()
                .mapColor(net.minecraft.world.level.material.MapColor.COLOR_CYAN)
                .strength(2.5F)
                .sound(net.minecraft.world.level.block.SoundType.METAL)
                .lightLevel(state -> 7));
    }

    @Override
    protected MapCodec<? extends BaseEntityBlock> codec() {
        return simpleCodec(SoundwavePlayerBlock::new);
    }

    @Override
    protected RenderShape getRenderShape(BlockState state) {
        return RenderShape.MODEL;
    }

    @Override
    public @Nullable BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new SoundwavePlayerBlockEntity(pos, state);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos,
                                               Player player, BlockHitResult hit) {
        if (!level.isClientSide && level.getBlockEntity(pos) instanceof SoundwavePlayerBlockEntity player_be) {
            if (player_be.isPlaying()) {
                player_be.stop();
            } else {
                player_be.cycleTrack();
                player.displayClientMessage(Component.translatable(
                        "command.transformers_g1.music_playing", player_be.currentTrack()), true);
            }
            level.playSound(null, pos, SoundEvents.NOTE_BLOCK_HAT.value(), SoundSource.BLOCKS, 0.6F, 1.4F);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    @Override
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state,
                                                                  BlockEntityType<T> type) {
        if (level.isClientSide) {
            return createTickerHelper(type, TransformerRegistry.SOUNDWAVE_PLAYER_ENTITY.get(),
                    SoundwavePlayerBlockEntity::clientTick);
        }
        return null;
    }
}
