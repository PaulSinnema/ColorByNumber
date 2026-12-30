namespace ColorByNumber.Game;

/// <summary>Colours and region colour numbers, as read by board.js.</summary>
public sealed record PictureContent(string[] Palette, int[] Regions);

/// <summary>State of the picture that is being coloured.</summary>
public sealed class ColoringSession
{
    private readonly PictureContent content;
    private readonly List<int> filled;
    private readonly HashSet<int> filledSet;
    private readonly int[] totals;
    private readonly int[] done;

    public ColoringSession(PictureInfo picture, PictureContent content, IEnumerable<int> filledBefore)
    {
        Picture = picture;
        this.content = content;
        filled = filledBefore.Where(r => r >= 0 && r < content.Regions.Length).Distinct().ToList();
        filledSet = [.. filled];
        totals = new int[content.Palette.Length];
        done = new int[content.Palette.Length];
        foreach (var color in content.Regions) totals[color]++;
        foreach (var region in filled) done[content.Regions[region]]++;
        SelectedColor = FirstOpenColor(0);
    }

    public PictureInfo Picture { get; }
    public IReadOnlyList<string> Palette => content.Palette;
    /// <summary>Filled regions in order of colouring; the order is used for the replay.</summary>
    public IReadOnlyList<int> Filled => filled;
    public int SelectedColor { get; private set; }
    public bool IsComplete => filled.Count == content.Regions.Length;

    public double Progress(int color) => (double)done[color] / totals[color];
    public bool IsColorDone(int color) => done[color] == totals[color];
    public int ColorOf(int region) => content.Regions[region];
    public bool IsFilled(int region) => filledSet.Contains(region);

    public void SelectColor(int color)
    {
        if (!IsColorDone(color)) SelectedColor = color;
    }

    /// <summary>Colours the region if it has the selected number.</summary>
    public bool TryFill(int region)
    {
        if (ColorOf(region) != SelectedColor || !filledSet.Add(region)) return false;

        filled.Add(region);
        done[SelectedColor]++;
        if (IsColorDone(SelectedColor)) SelectedColor = FirstOpenColor(SelectedColor);
        return true;
    }

    /// <summary>First unfinished colour from the given one; wraps around.</summary>
    private int FirstOpenColor(int start)
    {
        for (var i = 0; i < totals.Length; i++)
        {
            var color = (start + i) % totals.Length;
            if (!IsColorDone(color)) return color;
        }
        return start;
    }
}
