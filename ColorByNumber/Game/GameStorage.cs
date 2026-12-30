using System.Text.Json;
using System.Text.Json.Serialization;
using Microsoft.JSInterop;

namespace ColorByNumber.Game;

public sealed class Settings
{
    public bool? Dark { get; set; } // Null follows the system setting
    public string? OpenPicture { get; set; }
}

/// <summary>Coloured regions of one picture; only valid for the same picture revision.</summary>
public sealed record Progress(string Revision, List<int> Filled);

// Source generated, so it survives trimming on publish
[JsonSerializable(typeof(Settings))]
[JsonSerializable(typeof(Progress))]
internal sealed partial class StorageJsonContext : JsonSerializerContext;

/// <summary>Stores settings and progress in the browser.</summary>
public sealed class GameStorage(IJSRuntime js)
{
    private const string SettingsKey = "colorbynumber.settings";
    private const string ProgressPrefix = "colorbynumber.picture.";

    public ValueTask<bool> IsSystemDarkAsync() => js.InvokeAsync<bool>("systemTheme.isDark");

    public async Task<Settings> LoadSettingsAsync() =>
        Parse(await ReadAsync(SettingsKey), StorageJsonContext.Default.Settings) ?? new Settings();

    public Task SaveSettingsAsync(Settings settings) =>
        WriteAsync(SettingsKey, JsonSerializer.Serialize(settings, StorageJsonContext.Default.Settings));

    public async Task<List<int>> LoadProgressAsync(PictureInfo picture)
    {
        var progress = Parse(await ReadAsync(ProgressPrefix + picture.Id), StorageJsonContext.Default.Progress);
        return progress?.Revision == picture.Revision ? progress.Filled : [];
    }

    public Task SaveProgressAsync(PictureInfo picture, IEnumerable<int> filled) =>
        WriteAsync(ProgressPrefix + picture.Id,
            JsonSerializer.Serialize(new Progress(picture.Revision, filled.ToList()), StorageJsonContext.Default.Progress));

    public async Task ClearProgressAsync(PictureInfo picture)
    {
        try
        {
            await js.InvokeVoidAsync("localStorage.removeItem", ProgressPrefix + picture.Id);
        }
        catch (JSException)
        {
            // Storage blocked
        }
    }

    private async Task<string?> ReadAsync(string key)
    {
        try
        {
            return await js.InvokeAsync<string?>("localStorage.getItem", key);
        }
        catch (JSException)
        {
            return null; // Storage blocked
        }
    }

    private async Task WriteAsync(string key, string json)
    {
        try
        {
            await js.InvokeVoidAsync("localStorage.setItem", key, json);
        }
        catch (JSException)
        {
            // Storage blocked or full: keep playing without saving
        }
    }

    private static T? Parse<T>(string? json, System.Text.Json.Serialization.Metadata.JsonTypeInfo<T> type) where T : class
    {
        try
        {
            return json is null ? null : JsonSerializer.Deserialize(json, type);
        }
        catch (JsonException)
        {
            return null; // Unreadable data: start fresh
        }
    }
}
