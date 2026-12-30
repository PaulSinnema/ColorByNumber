using ColorByNumber;
using ColorByNumber.Game;
using Microsoft.AspNetCore.Components.WebAssembly.Hosting;

var builder = WebAssemblyHostBuilder.CreateDefault(args);
builder.RootComponents.Add<App>("#app");
builder.Services.AddScoped(_ => new HttpClient { BaseAddress = new Uri(builder.HostEnvironment.BaseAddress) });
builder.Services.AddScoped<PictureLibrary>();
builder.Services.AddScoped<GameStorage>();

await builder.Build().RunAsync();
