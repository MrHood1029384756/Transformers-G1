package com.example.examplemod;

import com.mojang.brigadier.arguments.FloatArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.brigadier.suggestion.SuggestionProvider;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.network.chat.Component;
import net.neoforged.neoforge.event.RegisterCommandsEvent;

public final class G1Commands {
    private static final SuggestionProvider<CommandSourceStack> TRACK_SUGGESTIONS =
            (context, builder) -> SharedSuggestionProvider.suggest(TransformerRegistry.MUSIC_TRACKS, builder);

    private static final SuggestionProvider<CommandSourceStack> TRANSFORMER_SUGGESTIONS =
            (context, builder) -> SharedSuggestionProvider.suggest(TransformerRegistry.TRANSFORMERS.keySet(), builder);

    private G1Commands() {
    }

    public static void registerCommands(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("g1")
                .then(Commands.literal("set")
                        .then(Commands.argument("player", EntityArgument.player())
                                .executes(ctx -> setRatchet(ctx))))
                .then(Commands.literal("clear")
                        .then(Commands.argument("player", EntityArgument.player())
                                .executes(ctx -> clearRatchet(ctx))))
                .then(Commands.literal("form")
                        .executes(ctx -> toggleForm(ctx))
                        .then(Commands.literal("robot")
                                .executes(ctx -> setForm(ctx, 0)))
                        .then(Commands.literal("vehicle")
                                .executes(ctx -> setForm(ctx, 1))))
                .then(Commands.literal("energon")
                        .then(Commands.literal("add")
                                .then(Commands.argument("amount", FloatArgumentType.floatArg(-100.0F, 100.0F))
                                        .executes(ctx -> addEnergon(ctx))))
                        .then(Commands.literal("set")
                                .then(Commands.argument("amount", FloatArgumentType.floatArg(0.0F, 100.0F))
                                        .executes(ctx -> setEnergon(ctx)))))
                .then(Commands.literal("transformer")
                        .then(Commands.argument("name", StringArgumentType.word())
                                .suggests(TRANSFORMER_SUGGESTIONS)
                                .executes(ctx -> setTransformer(ctx))))
                .then(Commands.literal("music")
                        .then(Commands.literal("play")
                                .executes(ctx -> playMusic(ctx, ""))
                                .then(Commands.argument("track", StringArgumentType.word())
                                        .suggests(TRACK_SUGGESTIONS)
                                        .executes(ctx -> playMusic(ctx, StringArgumentType.getString(ctx, "track")))))
                        .then(Commands.literal("stop")
                                .executes(ctx -> stopMusic(ctx)))));
    }

    private static int setRatchet(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        var player = EntityArgument.getPlayer(ctx, "player");
        TransformerActionHandler.equipRatchet(player);
        return 1;
    }

    private static int clearRatchet(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        var player = EntityArgument.getPlayer(ctx, "player");
        TransformerActionHandler.clearRatchet(player);
        return 1;
    }

    private static int toggleForm(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        var player = ctx.getSource().getPlayerOrException();
        boolean ok = TransformerActionHandler.transformPlayer(player, -1);
        return ok ? 1 : 0;
    }

    private static int setForm(CommandContext<CommandSourceStack> ctx, int form) throws CommandSyntaxException {
        var player = ctx.getSource().getPlayerOrException();
        boolean ok = TransformerActionHandler.transformPlayer(player, form);
        if (ok) {
            ctx.getSource().sendSuccess(() -> Component.translatable(
                    "command.transformers_g1.form_set", form == 1 ? "vehicle" : "robot"), true);
        }
        return ok ? 1 : 0;
    }

    private static int addEnergon(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        var player = ctx.getSource().getPlayerOrException();
        TransformerActionHandler.addEnergon(player, FloatArgumentType.getFloat(ctx, "amount"));
        return 1;
    }

    private static int setEnergon(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        var player = ctx.getSource().getPlayerOrException();
        float amount = FloatArgumentType.getFloat(ctx, "amount");
        TransformerActionHandler.setEnergon(player, amount);
        ctx.getSource().sendSuccess(() -> Component.translatable(
                "command.transformers_g1.energon_set", amount), true);
        return 1;
    }

    private static int setTransformer(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        var player = ctx.getSource().getPlayerOrException();
        String name = StringArgumentType.getString(ctx, "name");
        if (!TransformerRegistry.isKnownTransformer(name)) {
            ctx.getSource().sendFailure(Component.translatable(
                    "command.transformers_g1.unknown_transformer", name));
            return 0;
        }
        var state = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE,
                state.withTransformer(TransformerRegistry.indexOf(name)));
        TransformerActionHandler.syncEnergon(player);
        ctx.getSource().sendSuccess(() -> Component.translatable(
                "command.transformers_g1.transformer_set", name), true);
        return 1;
    }

    private static int playMusic(CommandContext<CommandSourceStack> ctx, String track) throws CommandSyntaxException {
        var player = ctx.getSource().getPlayerOrException();
        String resolved = track.isEmpty()
                ? TransformerActionHandler.nextTrack(player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).currentTrack())
                : track;
        if (!TransformerRegistry.MUSIC.containsKey(resolved)) {
            ctx.getSource().sendFailure(Component.translatable(
                    "command.transformers_g1.unknown_transformer", resolved));
            return 0;
        }
        TransformerActionHandler.playMusic(player, resolved);
        return 1;
    }

    private static int stopMusic(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        var player = ctx.getSource().getPlayerOrException();
        TransformerActionHandler.stopMusic(player);
        return 1;
    }
}
