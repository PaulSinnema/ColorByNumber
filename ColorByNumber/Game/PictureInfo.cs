namespace ColorByNumber.Game;

/// <summary>Gallery entry; the revision changes when the regions change.</summary>
public sealed record PictureInfo(string Id, string Title, string Category, int Regions, int Colors, string Revision);
