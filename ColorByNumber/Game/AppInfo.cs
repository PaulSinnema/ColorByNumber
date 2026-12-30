using System.Reflection;

namespace ColorByNumber.Game;

public static class AppInfo
{
    /// <summary>Version from the project file; also used in addresses to bypass caches.</summary>
    public static string Version { get; } = typeof(AppInfo).Assembly
        .GetCustomAttribute<AssemblyInformationalVersionAttribute>()?.InformationalVersion ?? "0.0.0";
}
