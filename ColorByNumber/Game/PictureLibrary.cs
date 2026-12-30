using System.Net.Http.Json;
using System.Text.Json;
using System.Text.Json.Serialization;

namespace ColorByNumber.Game;

// Source generated, so it survives trimming on publish
[JsonSourceGenerationOptions(JsonSerializerDefaults.Web)]
[JsonSerializable(typeof(List<PictureInfo>))]
internal sealed partial class PictureJsonContext : JsonSerializerContext;

/// <summary>All pictures that can be coloured.</summary>
public sealed class PictureLibrary(HttpClient http)
{
    public IReadOnlyList<PictureInfo> Pictures { get; private set; } = [];

    public IEnumerable<string> Categories => Pictures.Select(p => p.Category).Distinct();

    public async Task LoadAsync() =>
        Pictures = await http.GetFromJsonAsync($"pictures/index.json?v={AppInfo.Version}",
            PictureJsonContext.Default.ListPictureInfo) ?? [];

    public PictureInfo? Find(string? id) => Pictures.FirstOrDefault(p => p.Id == id);
}
